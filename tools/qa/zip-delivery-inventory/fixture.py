import io
import warnings
import stat
import zipfile

DEMO={"材料/说明.txt":"模拟说明页，不包含真实数据。",
      "材料/报价表.csv":"品名,数量\n模拟件,1\n",
      "材料/报价复件.csv":"品名,数量\n模拟件,1\n",
      "材料/合同草稿.txt":"",
      "材料/审批.TXT":"模拟审批信息。"}
def create(pairs=None):
    if pairs is None: pairs=list(DEMO.items())
    blob=io.BytesIO()
    with zipfile.ZipFile(blob,"w") as z:
        for n, data in pairs:
            if isinstance(n,str):
                i=zipfile.ZipInfo(n,(2026,12,16,0,0,0))
                i.external_attr=(stat.S_IFDIR if n.endswith("/") else stat.S_IFREG)<<16
                i.compress_type=zipfile.ZIP_DEFLATED
            else:i=n
            with warnings.catch_warnings():
                warnings.simplefilter("ignore",UserWarning)
                z.writestr(i,data)
    return blob.getvalue()
if __name__=="__main__":
    from pathlib import Path
    import sys
    Path(sys.argv[1]).write_bytes(create())
