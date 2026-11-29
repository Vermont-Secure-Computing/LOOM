import subprocess, tempfile
from pathlib import Path
from reference import digest
root=Path(__file__).resolve().parent
subprocess.run(['gnatmake','-gnat2022','-gnata','-gnato','keccak.adb'],cwd=root,check=True)
with tempfile.TemporaryDirectory() as tmp:
    p=Path(tmp)/'input'
    for data in [b'abc']+[bytes(i%256 for i in range(n)) for n in (0,1,167,168,169,336,4097)]:
        p.write_bytes(data)
        actual=subprocess.check_output([str(root/'keccak'),str(p)],text=True).strip()
        assert actual==digest(data),(len(data),actual,digest(data))
        print('PASS',len(data),actual)
