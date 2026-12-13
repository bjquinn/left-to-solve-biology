"""Prepare two public reference assemblies. Requires Python 3.12."""
from pathlib import Path
import gzip, hashlib, json, sys, tarfile, urllib.request, shutil

SOURCES = {
    "ce11": ("chromFa.tar.gz", "1162602c0ad3c0e06710350e4c75eab8",
             "4d9e449c80a412675a66db9bb256fafc5f46d685439b3a8b38c7c680bcaf88a1"),
    "dm6": ("dm6.fa.gz", "4a5777324403eff92c3650c30af30120",
            "2fcace3b24c50300d8ced6ad8fb465ac51cb4820cc20ad6ff801aabd7046aa82"),
}
TABLE = bytes(b"ACGT".find(bytes([c]).upper()) if c in b"ACGTacgt" else 4 for c in range(256))

def files(assembly,path):
    if assembly=="ce11":
        with tarfile.open(path,"r:gz") as tar:
            for member in tar:
                if not member.isfile():continue
                if not member.name.endswith(".fa"):raise ValueError(member.name)
                with tar.extractfile(member) as h:
                    yield h
    else:
        with gzip.open(path,"rb") as h:
            yield h

def prepare(name):
    file, md5, sha256 = SOURCES[name]
    path=Path(file)
    base="https://hgdownload.soe.ucsc.edu/goldenPath/"+name+"/bigZips/"
    if not path.exists() and "--fetch" in sys.argv:
        with urllib.request.urlopen(base+file,timeout=150) as src, path.open('xb') as dest:
            shutil.copyfileobj(src, dest)
    for algorithm,digest in (("md5",md5),("sha256",sha256)):
        with path.open('rb') as handle:
            if hashlib.file_digest(handle,algorithm).hexdigest()!=digest:
                raise ValueError((file,algorithm))
    records=[]
    with open(name+".codes","wb") as output:
        for f in files(name,path):
            record=None
            for line in f:
                if line.startswith(b'>'):
                    if records:output.write(bytes([5]))
                    record=dict(name=line.split()[0][1:].decode('ascii'), start=output.tell(), length=0)
                    records.append(record)
                else:
                    data=line.strip().translate(TABLE)
                    output.write(data)
                    record["length"]+=len(data)
    if len(records)!=len({r["name"] for r in records}):raise ValueError("duplicate name")
    with open(name+".codes","rb") as f:
        digest=hashlib.file_digest(f,"sha256").hexdigest()
    Path(name+".records.json").write_text(json.dumps(records,indent=1)+"\n", encoding="utf-8")
    print(name,len(records),sum(r["length"] for r in records),digest,flush=True)

if __name__=="__main__":
    for assembly in SOURCES:prepare(assembly)
