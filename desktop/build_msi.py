"""Create an x64, per-user Windows Installer from the audited native files."""
from __future__ import annotations

import argparse
import hashlib
from pathlib import Path
import subprocess
import sys
import uuid
import xml.etree.ElementTree as ET

from check_bundle import audit

ROOT = Path(__file__).resolve().parents[1]
UPGRADE = "21CBFB88-A233-47DC-A153-6AC5264D8D74"
VERSION = (ROOT / "desktop/VERSION").read_text(encoding="ascii").strip()
REGISTRY = r"Software\ECNUchat\Desktop\Components"


def ident(label: str, path: str) -> str:
    return label + hashlib.sha256(path.casefold().encode()).hexdigest()[:30]


def component(parent, feature, path):
    cid = ident("C", path)
    guid = str(uuid.uuid5(uuid.UUID(UPGRADE), path.casefold())).upper()
    obj = ET.SubElement(parent, "Component", Id=cid, Guid=guid, Win64="yes")
    ET.SubElement(obj, "RegistryValue", Root="HKCU", Key=REGISTRY, Name=cid, Type="string",
                  Value="[INSTALLFOLDER]", KeyPath="yes")
    ET.SubElement(feature, "ComponentRef", Id=cid)
    return obj


def build(wix: Path, connected: bool):
    if sys.platform != "win32":
        raise OSError("Use a 64-bit Windows build host")
    frozen = ROOT / "build/frozen/ECNUchat"
    audit(frozen, connected=connected)
    work = ROOT / "build/msi"
    work.mkdir(parents=True, exist_ok=True)
    output = ROOT / "dist" / "ECNUchat-Windows-x64.msi"
    output.parent.mkdir(parents=True, exist_ok=True)
    exe = frozen / "ECNUchat.exe"
    doc = ET.Element("Wix", xmlns="http://schemas.microsoft.com/wix/2006/wi")
    product = ET.SubElement(doc, "Product", Id="*", Name="ECNUchat", Language="2052",
                            Codepage="936", Version=VERSION, Manufacturer="ECNUchat", UpgradeCode=UPGRADE)
    ET.SubElement(product, "Package", InstallerVersion="500", Compressed="yes",
                  InstallScope="perUser", InstallPrivileges="limited", SummaryCodepage="936")
    ET.SubElement(product, "MajorUpgrade", AllowSameVersionUpgrades="yes",
                  DowngradeErrorMessage="已经安装了更新版本的 ECNUchat。")
    ET.SubElement(product, "MediaTemplate", EmbedCab="yes", CompressionLevel="medium")
    ET.SubElement(product, "Icon", Id="ChatIcon.exe", SourceFile=str(exe))
    ET.SubElement(product, "Property", Id="ARPPRODUCTICON", Value="ChatIcon.exe")
    ET.SubElement(product, "UIRef", Id="WixUI_Minimal")
    license_text = (ROOT / "LICENSE").read_text(encoding="utf-8").strip()
    license_text = license_text.replace("\\", "\\\\").replace("{", "\\{").replace("}", "\\}")
    license_file = work / "license.rtf"
    license_file.write_text(r"{\rtf1\ansi\deff0{\fonttbl{\f0 Segoe UI;}}\f0\fs18 "
                             + license_text.replace("\n", "\\par\n") + "}", encoding="ascii")
    ET.SubElement(product, "WixVariable", Id="WixUILicenseRtf", Value=str(license_file))
    feature = ET.SubElement(product, "Feature", Id="Desktop", Title="ECNUchat", Level="1",
                            Absent="disallow")
    target = ET.SubElement(product, "Directory", Id="TARGETDIR", Name="SourceDir")
    base = ET.SubElement(target, "Directory", Id="LocalAppDataFolder")
    programs = ET.SubElement(base, "Directory", Id="LocalPrograms", Name="Programs")
    install = ET.SubElement(programs, "Directory", Id="INSTALLFOLDER", Name="ECNUchat")

    def populate(folder, node):
        relative = folder.relative_to(frozen).as_posix()
        obj = component(node, feature, "directory/" + relative)
        ET.SubElement(obj, "RemoveFolder", Id=ident("R", relative), On="uninstall")
        for path in sorted(folder.iterdir(), key=lambda p: p.name.lower()):
            if path.is_symlink() or path.is_junction() or not path.resolve().is_relative_to(frozen):
                raise ValueError("Unexpected link in bundle")
            key = path.relative_to(frozen).as_posix()
            if path.is_dir():
                child = ET.SubElement(node, "Directory", Id=ident("D", key), Name=path.name)
                populate(path, child)
            else:
                ET.SubElement(obj, "File", Id=ident("F", key), Name=path.name, Source=str(path))

    populate(frozen, install)
    for dest in ("ProgramMenuFolder", "DesktopFolder"):
        node = ET.SubElement(target, "Directory", Id=dest)
        link = component(node, feature, "link/" + dest)
        ET.SubElement(link, "Shortcut", Id="Chat_" + dest, Name="ECNUchat",
                      Description="打开 ECNUchat", Target="[INSTALLFOLDER]ECNUchat.exe",
                      WorkingDirectory="INSTALLFOLDER", Icon="ChatIcon.exe", IconIndex="0")
    source = work / "ECNUchat.wxs"
    obj_file = source.with_suffix(".wixobj")
    ET.indent(doc)
    ET.ElementTree(doc).write(source, encoding="utf-8", xml_declaration=True)
    subprocess.run([wix / "candle.exe", "-nologo", "-arch", "x64", "-out", obj_file, source],
                   check=True, cwd=work)
    subprocess.run([wix / "light.exe", "-nologo", "-ext", "WixUIExtension", "-cultures:zh-CN",
                    "-sval", "-spdb", "-out", output, obj_file], check=True, cwd=work)
    print(output.name, hashlib.sha256(output.read_bytes()).hexdigest())


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--wix", type=Path, default=ROOT / "build/wix314")
    cli.add_argument("--connected", action="store_true")
    args = cli.parse_args()
    build(args.wix.resolve(), args.connected)
