"""Include adjacent DLLs shipped by the Windows camera-enumeration wheel."""
from PyInstaller.utils.hooks import collect_delvewheel_libs_directory

datas, binaries = collect_delvewheel_libs_directory("cv2_enumerate_cameras")
