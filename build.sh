set -e
export WINEPREFIX=/workspace/exwifi/.wine WINEDEBUG=-all
cd /workspace/hde-fresh
PY='C:\Python311\python.exe'
V=3.9.4
rm -rf build "dist/HYPERION DIGITAL EX"
wine "$PY" -m PyInstaller --noconfirm "HYPERION DIGITAL EX.spec" > build_dir.log 2>&1; echo DIR_DONE
wine "$PY" -m PyInstaller --noconfirm --workpath build_onefile --distpath dist_onefile "HYPERION DIGITAL EX onefile.spec" > build_1f.log 2>&1
cp "dist_onefile/HYPERION DIGITAL EX.exe" dist/HYPERION.DIGITAL.EX.Portable.exe; echo ONEFILE_DONE
wine "C:\\InnoSetup\\ISCC.exe" installer.iss > build_iss.log 2>&1; echo ISS_DONE
cd dist && echo ZIP_SKIPPED_portable_is_plain_exe
sha256sum HYPERION.DIGITAL.EX.Portable.exe HYPERION.DIGITAL.EX.Setup.$V.exe
