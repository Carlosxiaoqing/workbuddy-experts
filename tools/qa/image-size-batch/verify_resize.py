"""Acceptance: unpack actual distributed ZIP and exercise its subprocess CLI."""
from pathlib import Path
import hashlib
import io
import json
import os
import struct
import subprocess
import sys
import tempfile
import unittest
import zipfile
from PIL import Image, ImageCms, ImageDraw, PngImagePlugin

ROOT = Path(__file__).resolve().parents[3]
SLUG = "image-size-batch"
VERSION = "1.0.0"
ZIP = ROOT / "skills" / SLUG / (SLUG+"-"+VERSION+".zip")
PACKAGE_HASH = "5471e58b2f6ea495b1ae02552daccd897dc1a6609c483af8affd93c1ad6ed7e7"

def hashfile(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

class QA(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.unpack = tempfile.TemporaryDirectory()
        cls.home = Path(cls.unpack.name)
        assert hashfile(ZIP)==PACKAGE_HASH
        with zipfile.ZipFile(ZIP) as z:
            assert z.testzip() is None
            assert all(len(n.split("/"))<=3 and n.startswith(SLUG+"/") and ".." not in n.split("/") for n in z.namelist())
            assert len(z.namelist())==len(set(z.namelist()))
            z.extractall(cls.home)
        cls.script = cls.home / SLUG / "scripts" / "resize.py"
    @classmethod
    def tearDownClass(cls):
        cls.unpack.cleanup()

    def setUp(self):
        self.t=tempfile.TemporaryDirectory()
        self.addCleanup(self.t.cleanup)
        self.base=Path(self.t.name)
        self.out=self.base/"新 结果"

    def save(self,name="input.jpg",mode="RGB",size=(240,120),**kwargs):
        path=self.base/name
        path.parent.mkdir(parents=True,exist_ok=True)
        im=Image.new(mode,size)
        im.save(path,**kwargs)
        return path

    def cli(self,*paths,extra=(),w="120",h="120",output=None,demo=False,ok=True):
        cmd=[sys.executable,"-I","-B",str(self.script),"--max-width",str(w),"--max-height",str(h),"--output-dir",str(output or self.out)]
        if demo: cmd.append("--demo")
        for i in paths:
            cmd+=["--input",str(i)]
        cmd+=list(extra)
        before={i:hashfile(i) for i in paths if isinstance(i,Path) and i.is_file()}
        r=subprocess.run(cmd,capture_output=True,text=True,encoding="utf-8",timeout=50)
        for i,digest in before.items(): self.assertEqual(hashfile(i),digest)
        if ok:
            self.assertEqual(r.returncode,0,r.stderr)
            j=json.loads((output or self.out).joinpath("report.json").read_text())
            self.assertEqual(json.loads(r.stdout)["count"],j["count"])
            self.assertEqual(len(j["images"]),j["count"])
            return j
        self.assertNotEqual(r.returncode,0,r.stdout)
        return r

    def result(self,n=1):
        return Image.open(next(self.out.glob(f"image-{n:03d}.*")))

    def test_01_demo_exact(self):
        j=self.cli(demo=True)
        a,b=j["images"]
        self.assertEqual(a["raw_pixels"],[160,80])
        self.assertEqual(a["display_pixels"],[80,160])
        self.assertEqual(a["output_pixels"],[60,120])
        self.assertEqual(b["output_pixels"],[60,120])
        self.assertTrue(b["alpha_preserved"])
        with self.result(2) as im:
            self.assertEqual(im.mode,"RGBA")
            self.assertEqual(im.getpixel((0,0))[3],0)

    def test_02_no_enlargement(self):
        p=self.save(size=(12,8))
        self.assertEqual(self.cli(p,w=600,h=1200)["images"][0]["output_pixels"],[12,8])

    def test_03_aspect_landscape(self):
        self.assertEqual(self.cli(self.save(size=(360,180)),w=100,h=99)["images"][0]["output_pixels"],[100,50])
    def test_04_aspect_portrait(self):
        self.assertEqual(self.cli(self.save(size=(180,360)),w=100,h=99)["images"][0]["output_pixels"],[49,99])
    def test_05_ultrathin(self):
        self.assertEqual(self.cli(self.save(size=(10000,1)),w=1,h=1)["images"][0]["output_pixels"],[1,1])
    def test_06_square(self):
        self.assertEqual(self.cli(self.save(size=(33,33)),w=8,h=9)["images"][0]["output_pixels"],[8,8])
    def test_07_orientation_6_and_metadata(self):
        e=Image.Exif(); e[274]=6;e[270]="private-caption-ABC"
        p=self.save(exif=e)
        j=self.cli(p)
        self.assertEqual(j["images"][0]["output_pixels"],[60,120])
        with self.result() as im:
            self.assertFalse(im.getexif())
            self.assertEqual(im.size,(60,120))
        self.assertNotIn(b"private-caption-ABC",(self.out/"image-001.jpg").read_bytes())
    def test_08_orientation_8_content(self):
        p=self.base/"land.jpg"
        im=Image.new("RGB",(160,80),"red")
        ImageDraw.Draw(im).rectangle((80,0,159,79),fill="blue")
        ex=Image.Exif();ex[274]=8;im.save(p,exif=ex)
        self.cli(p,w=160,h=160)
        with self.result() as out:
            self.assertGreater(out.getpixel((40,12))[2],220)
            self.assertGreater(out.getpixel((40,140))[0],220)
    def test_09_orientation_mirror(self):
        p=self.base/"mirror.jpg"
        im=Image.new("RGB",(80,60),"red");ImageDraw.Draw(im).rectangle((40,0,79,59),fill="blue")
        ex=Image.Exif();ex[274]=2;im.save(p,exif=ex)
        self.cli(p)
        with self.result() as out:
            self.assertGreater(out.getpixel((10,20))[2],220)
            self.assertGreater(out.getpixel((70,20))[0],220)
    def test_10_invalid_orientation(self):
        ex=Image.Exif();ex[274]=99;p=self.save(exif=ex)
        self.assertNotEqual(self.cli(p,ok=False).returncode,0);self.assertFalse(self.out.exists())
    def test_11_rgba_alpha(self):
        p=self.base/"alpha.png";im=Image.new("RGBA",(80,120),(10,30,70,125));im.save(p)
        j=self.cli(p,w=40,h=60);self.assertTrue(j["images"][0]["alpha_preserved"])
        with self.result() as out:
            px=out.getpixel((20,30));self.assertEqual(px[3],125)
            self.assertTrue(all(abs(a-b)<=1 for a,b in zip(px[:3],(10,30,70))))
    def test_12_palette_transparency(self):
        p=self.base/"palette.png";im=Image.new("P",(80,60),0);im.putpalette([10,30,70]+[0]*765)
        im.putpixel((20,20),1);im.save(p,transparency=0)
        self.cli(p)
        with self.result() as out:self.assertEqual(out.getpixel((0,0))[3],0);self.assertEqual(out.getpixel((20,20))[3],255)
    def test_13_grayscale_trns(self):
        p=self.base/"trans.png";im=Image.new("L",(30,20),30);im.putpixel((5,5),90);im.save(p,transparency=30)
        self.cli(p)
        with self.result() as out:self.assertEqual(out.getpixel((0,0))[3],0);self.assertEqual(out.getpixel((5,5))[3],255)
    def test_14_la_alpha(self):
        p=self.base/"gray.png";Image.new("LA",(80,60),(90,125)).save(p)
        self.cli(p,w=40,h=30)
        with self.result() as out:
            px=out.getpixel((20,15));self.assertEqual(px[1],125);self.assertLessEqual(abs(px[0]-90),1)
    def test_15_png_text_privacy(self):
        m=PngImagePlugin.PngInfo();m.add_text("private","SENSITIVE");m.add_itxt("private2","SECRET-LONG")
        p=self.save("text.png",pnginfo=m)
        self.cli(p)
        with self.result() as out:self.assertNotIn("private",out.info);self.assertNotIn("private2",out.info)
        self.assertNotIn(b"SECRET-LONG",(self.out/"image-001.png").read_bytes())
    def test_16_icc_kept(self):
        profile=ImageCms.ImageCmsProfile(ImageCms.createProfile("sRGB")).tobytes()
        p=self.save("profile.png",icc_profile=profile)
        j=self.cli(p)
        self.assertEqual(j["images"][0]["icc"],"retained")
        with self.result() as out:self.assertEqual(out.info["icc_profile"],profile)
    def test_17_icc_strip_explicit(self):
        profile=ImageCms.ImageCmsProfile(ImageCms.createProfile("sRGB")).tobytes()
        p=self.save(icc_profile=profile)
        j=self.cli(p,extra=("--strip-icc",))
        self.assertEqual(j["images"][0]["icc"],"removed_on_request")
        with self.result() as out:self.assertNotIn("icc_profile",out.info)
    def test_18_other_color_tag_warning(self):
        m=PngImagePlugin.PngInfo();m.add(b"gAMA",struct.pack(">I",45455))
        p=self.save("gamma.png",pnginfo=m)
        j=self.cli(p)
        self.assertTrue(j["images"][0]["other_color_tags_dropped"])
        with self.result() as out:self.assertNotIn("gamma",out.info)
    def test_19_format_mislabel(self):
        p=self.save("false.jpg",format="PNG")
        self.cli(p,ok=False);self.assertFalse(self.out.exists())
    def test_20_corrupt_rollback(self):
        p=self.save("valid.jpg")
        bad=self.base/"bad.png";bad.write_bytes(b"not valid")
        self.cli(p,bad,ok=False)
        self.assertFalse(self.out.exists())
    def test_21_existing_output_protected(self):
        self.out.mkdir();f=self.out/"image-001.jpg";f.write_bytes(b"do not overwrite")
        self.cli(self.save(),ok=False)
        self.assertEqual(f.read_bytes(),b"do not overwrite")
        self.assertEqual(len(list(self.out.iterdir())),1)
    def test_22_identical_basenames(self):
        a=self.save("left/product.png");b=self.save("right/product.png")
        j=self.cli(a,b)
        self.assertEqual([x["file"] for x in j["images"]],["image-001.png","image-002.png"])
        self.assertEqual(len(list(self.out.glob("*.png"))),2)
    def test_23_duplicate_source_refused(self):
        p=self.save()
        self.cli(p,p,ok=False);self.assertFalse(self.out.exists())
    def test_24_hardlink_same_file(self):
        p=self.save();q=self.base/"same.jpg";os.link(p,q)
        self.cli(p,q,ok=False);self.assertFalse(self.out.exists())
    def test_25_symlink_source(self):
        p=self.save();q=self.base/"symlink.jpg";q.symlink_to(p)
        self.cli(q,ok=False);self.assertFalse(self.out.exists())
    def test_26_symlink_output_parent(self):
        r=self.base/"redirect";d=self.base/"actual";d.mkdir();r.symlink_to(d,target_is_directory=True)
        self.cli(self.save(),output=r/"new",ok=False)
        self.assertFalse((d/"new").exists())
    def test_27_nonexistent_output_parent(self):
        self.cli(self.save(),output=self.base/"absent"/"new",ok=False)
        self.assertFalse((self.base/"absent").exists())
    def test_28_unsupported_cmyk(self):
        self.cli(self.save(mode="CMYK"),ok=False);self.assertFalse(self.out.exists())
    def test_29_high_depth_png(self):
        self.cli(self.save("depth.png",mode="I;16"),ok=False);self.assertFalse(self.out.exists())
    def test_30_apng_animation(self):
        p=self.base/"anim.png";im=Image.new("RGBA",(20,20),"red");im.save(p,save_all=True,append_images=[Image.new("RGBA",(20,20),"blue")],duration=100,loop=0)
        self.cli(p,ok=False);self.assertFalse(self.out.exists())
    def test_31_invalid_bounds(self):
        self.cli(self.save(),w=0,h=900,ok=False);self.assertFalse(self.out.exists())
    def test_32_bad_extension(self):
        p=self.save("a.gif",format="GIF");self.cli(p,ok=False);self.assertFalse(self.out.exists())
    def test_33_explicit_input_only(self):
        self.cli(ok=False);self.assertFalse(self.out.exists())
    def test_34_relative_path(self):
        self.cli("relative.jpg",ok=False);self.assertFalse(self.out.exists())
    def test_35_max_slot(self):
        self.cli(*[self.base/f"{n}.jpg" for n in range(31)],ok=False);self.assertFalse(self.out.exists())
    def test_36_report_no_source_names(self):
        p=self.save("SENSITIVE-person.jpg")
        self.cli(p)
        self.assertNotIn("SENSITIVE",(self.out/"report.json").read_text())
        self.assertNotIn(str(self.base),(self.out/"report.json").read_text())
    def test_37_invalid_quality(self):
        self.cli(self.save(),extra=("--jpeg-quality","96"),ok=False);self.assertFalse(self.out.exists())
    def test_38_oversize_file(self):
        p=self.base/"large.jpg"
        with p.open("wb") as f:f.truncate(50*1024*1024+1)
        self.cli(p,ok=False);self.assertFalse(self.out.exists())
    def test_39_pixel_limit(self):
        p=self.save("huge.png",size=(6000,4100),mode="1")
        self.cli(p,ok=False);self.assertFalse(self.out.exists())
    def test_40_root_file_not_dir(self):
        p=self.save();f=self.base/"out";f.write_bytes(b"protected")
        self.cli(p,output=f,ok=False);self.assertEqual(f.read_bytes(),b"protected")
    def test_41_missing_input(self):
        self.cli(self.base/"missing.png",ok=False);self.assertFalse(self.out.exists())
    def test_42_png_16bit_rgb_header_detection(self):
        # Construct a legal tiny 16-bit-per-channel PNG without using Pillow's encoder.
        import zlib
        def chunk(kind,payload):
            return struct.pack(">I",len(payload))+kind+payload+struct.pack(">I",zlib.crc32(kind+payload)&0xffffffff)
        data=b"\x89PNG\r\n\x1a\n"+chunk(b"IHDR",struct.pack(">IIBBBBB",1,1,16,2,0,0,0))+chunk(b"IDAT",zlib.compress(b"\0\xff\xff\0\0\0\0"))+chunk(b"IEND",b"")
        p=self.base/"high.png";p.write_bytes(data)
        self.cli(p,ok=False);self.assertFalse(self.out.exists())
    def test_43_one_bit_png(self):
        p=self.save("mono.png",mode="1")
        self.assertEqual(self.cli(p)["images"][0]["output_pixels"],[120,60])
    def test_44_alpha_png_with_orientation(self):
        p=self.base/"orient.png";im=Image.new("RGBA",(35,70),(10,30,70,128));ex=Image.Exif();ex[274]=6
        im.save(p,exif=ex)
        row=self.cli(p,w=70,h=35)["images"][0]
        self.assertEqual(row["output_pixels"],[70,35]);self.assertTrue(row["alpha_preserved"])
    def test_45_demo_input_mutually_exclusive(self):
        self.cli(self.save(),demo=True,ok=False);self.assertFalse(self.out.exists())
    def test_46_metadata_inspector_jpeg_dpi(self):
        p=self.save(dpi=(300,300))
        self.cli(p)
        with self.result() as out:self.assertNotEqual(out.info.get("dpi"),(300,300))
if __name__=="__main__":
    unittest.main(verbosity=2)
