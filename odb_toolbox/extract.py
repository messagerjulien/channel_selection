#### Credit to Léa Berthomier for this code

import netrc
import shutil
import tarfile
import time
from ftplib import FTP
from pathlib import Path
from typing import List

import os
nom = os.getenv('nom')
src = Path(os.getenv('chemin'))
dest = Path("/cnrm/obs/data1/messagerj/"+nom)


NETRC_PATH = Path.home() / ".netrc"


def login(ftp: FTP, server: str, dir: Path, netrc_path: Path):
    netrc_inst = netrc.netrc(netrc_path)
    creds = netrc_inst.authenticators(server)
    #print(server, creds)
    ftp.login(user=creds[0], passwd=creds[2])
    ftp.cwd(str(dir))


def get_list_files(
    server: str, folder: Path, netrc_path: Path = NETRC_PATH
) -> List[str]:
    with FTP(server) as ftp:
        login(
            ftp,
            server,
            folder,
            netrc_path,
        )
        file_list = ftp.nlst()
    return file_list


def download_file(server: str, src: Path, dest: Path, netrc_path: Path = NETRC_PATH):
    with FTP(server) as ftp:
        login(ftp, server, src.parent, netrc_path)
        with open(dest, "wb") as file:
            ftp.retrbinary("RETR " + src.name, file.write)


def upload_file(
    server: str, src_file: Path, dest_folder: Path, netrc_path: Path = NETRC_PATH
):
    with FTP(server) as ftp:
        login(ftp, server, dest_folder, netrc_path)
        with open(src_file, "rb") as file:
            ftp.storbinary(f"STOR {src_file.name}", file)


def safe_tar_extract(tar_path, dst_folder="."):
    """Extracts members from tar one by one, due to security issues."""
    with tarfile.open(tar_path) as tar:
        for member in tar.getmembers():
            if member.name.startswith(("/", "..")):
                raise ValueError(
                    f"Tar file contains at least one unsafe file {member.name}"
                )
            tar.extract(member, path=dst_folder)


def copy_with_lock(src_path: Path, dest_path: Path):
    """Copy files without conflict with reader"""
    lock = dest_path.parent / f"lock_file_{dest_path.stem}.txt"
    ok = False
    for _ in range(5):
        try:
            # Attempt to acquire a lock
            with open(lock, "x"):
                # Write the image
                shutil.copy(src_path, dest_path)
                lock.unlink()  # Release the lock
                ok = True
                break
        except FileExistsError:
            print("Another process is reading the image. Retrying in a moment...")
            time.sleep(1)
    if not ok:
        print(f"ERROR: Could not copy file {src_path} to {dest_path}")

download_file("hendrix.meteo.fr", src, dest, NETRC_PATH)
