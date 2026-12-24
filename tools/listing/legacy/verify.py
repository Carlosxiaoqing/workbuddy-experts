#!/usr/bin/env python3
"""Verify archived listing cards without installing or running any archived package."""
import hashlib
import json
from pathlib import Path
import re
import struct
from urllib.parse import unquote, urlsplit
from zipfile import ZipFile
import yaml

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
GAP = "static_archive_only"
UNKNOWN = "未复跑历史代码；本次未核验 WorkBuddy 桌面、实际后台类目、提审、审核或发布状态。"
API_ROOT = "https://open.workbuddy.cn/docs/"
CATS = {
    "02-Engineering": "技术工程", "03-GameSpatial": "游戏空间",
    "05-MarketingGrowth": "营销增长", "06-ContentCreative": "内容创作",
    "08-FinanceInvestment": "金融投资", "10-ProjectQuality": "项目质量",
}
SKILL_FIELDS = ("name", "display_name", "display_name_en", "description", "description_zh",
                "description_en", "version", "author")


def need(ok, detail):
    if not ok:
        raise ValueError(detail)


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def yaml_fields(z, name):
    lines = z.read(name).decode("utf-8-sig").splitlines()
    need(lines and lines[0].strip()=="---", "Missing frontmatter: "+name)
    stop = lines.index("---", 1)
    meta = yaml.safe_load("\n".join(lines[1:stop]))
    need(isinstance(meta, dict), "Frontmatter must be a mapping: "+name)
    return meta


def avatar_header(raw):
    if raw.startswith(b"\x89PNG\r\n\x1a\n") and raw[12:16]==b"IHDR":
        return "PNG", struct.unpack(">II", raw[16:24])
    if raw[:2] == b"\xff\xd8":
        pos=2
        frames={0xc0,0xc1,0xc2,0xc3,0xc5,0xc6,0xc7,0xc9,0xca,0xcb,0xcd,0xce,0xcf}
        while pos<len(raw):
            need(raw[pos]==255,"Invalid JPEG marker")
            while pos<len(raw) and raw[pos]==255:
                pos+=1
            need(pos+3<len(raw),"Truncated JPEG")
            kind=raw[pos]
            pos+=1
            if kind in {0xd9,0xda}:
                break
            length=int.from_bytes(raw[pos:pos+2],"big")
            need(length>=2 and pos+length<=len(raw),"Invalid JPEG segment")
            if kind in frames:
                need(length>=8,"Truncated JPEG frame")
                height,width=struct.unpack(">HH",raw[pos+3:pos+7])
                return "JPEG", (width,height)
            pos+=length
    raise ValueError("Unknown or incomplete image header")


def observe(row):
    sku,ver,path=row["slug"],row["version"],row["file"]
    pkg=ROOT/path
    sha=hashlib.sha256(pkg.read_bytes()).hexdigest()
    need(sha==row["sha256"], "Archive fingerprint != package index: "+path)
    d={"path":path,"slug":sku,"version":ver,"kind":row["kind"],
       "account":row.get("account"),"sha256":sha}
    with ZipFile(pkg) as z:
        need(z.testzip() is None, "ZIP CRC failure: "+path)
        if row["kind"]=="skill":
            loc=sku+"/SKILL.md"
            skill=yaml_fields(z,loc)
            release=json.loads(z.read(sku+"/release.json"))
            need((skill.get("name"),str(skill.get("version")),release.get("version"))==(sku,ver,ver),
                 "Skill version or name not equal to archive index: "+path)
            d.update(manifest=loc, display={"zh":skill.get("display_name"),"en":skill.get("display_name_en")},
                     required_fields_missing=[x for x in SKILL_FIELDS if not skill.get(x)],
                     examples_count={"zh":len(skill.get("examples_zh") or []),"en":len(skill.get("examples_en") or [])},
                     declares_tool_whitelist=bool(skill.get("allowed-tools")),
                     avatar_files_count=sum("/avatars/" in n and not n.endswith("/") for n in z.namelist()))
            return d
        loc=sku+"/.codebuddy-plugin/plugin.json"
        m=json.loads(z.read(loc))
        need((m["name"],m["version"],m["categoryId"])==(sku,ver,row["platform"]["category_id"]),
             "Expert identity/category differs from the archive index: "+path)
        d.update(manifest=loc,display=m["displayName"],profession=m["profession"],
                 category=m["categoryId"],zh_description_length=len(m["displayDescription"]["zh"]),
                 tags_count=len(m["tags"]),prompts_count=len(m["quickPrompts"]),
                 default_matches_first=bool(m["quickPrompts"] and m["defaultInitPrompt"]==m["quickPrompts"][0]),
                 plugin_is_name=m.get("plugin")==sku,
                 declares_dependencies=bool(m.get("dependencies")),mcp_config=any(n.endswith("/.mcp.json") for n in z.namelist()))
        a_name=sku+"/"+m["avatar"].removeprefix("./")
        raw=z.read(a_name)
        fmt, dims=avatar_header(raw)
        d["avatar"]={"path":a_name,"format":fmt,"dimensions":list(dims),"size_bytes":len(raw)}
        main=[f.removeprefix("./") for f in m["agents"] if Path(f).stem==m["agentName"]]
        need(len(main)==1, "Main Agent declaration ambiguous: "+path)
        src=sku+"/"+main[0]
        d["agent"]=src
        try:
            agent=yaml_fields(z,src)
        except yaml.YAMLError as e:
            d["agent_frontmatter"]="yaml_parse_error"
            d["agent_error_line"]=e.problem_mark.line+2
        else:
            same=agent.get("name")==m["agentName"] and all(m.get(key)==agent.get(key) for key in ("profession","displayName"))
            d["agent_frontmatter"]="fields_match" if same else "fields_differ"
        return d


def identity_notes(obs):
    if obs["kind"]=="skill":
        missing=obs["required_fields_missing"]
        yield "公开 Skill 必填字段未见缺失。" if not missing else "必填字段缺项："+ "、".join(missing)+"。"
        a=obs["examples_count"]
        yield f"包内可选示例：中文 {a['zh']} 条、英文 {a['en']} 条。"
        if not obs["declares_tool_whitelist"]:
            yield "未声明 Skill 工具白名单，不等于无权限或脚本无副作用。"
        yield "未见 avatars/ 素材。" if not obs["avatar_files_count"] else "包内有头像文件；是否需另交图标待核。"
        return
    n=obs["zh_description_length"]
    if not 40<=n<=50:
        yield f"**待修：**中文展示描述 {n} 字符（含标点），超出当前公开规范的 40–50。"
    else:
        yield f"中文展示描述 {n} 字符（含标点），落在当前公开规范的 40–50 范围。"
    p=obs["prompts_count"]
    if p!=3:
        yield f"**待修：**包内快捷提示有 {p} 条，公开规范固定 3 条。"
    else:
        yield "快捷提示 3 条。"
    if obs["tags_count"]!=3 or not obs["default_matches_first"] or not obs["plugin_is_name"]:
        yield "**待修：**标签数、首次提示一致性或 Plugin 标识未满足公开规范。"
    else:
        yield "标签 3 条；首次提示与首条相同；Plugin 标识与 name 一致。"
    if obs["agent_frontmatter"]=="yaml_parse_error":
        yield f"**待修：**主 Agent 文件的 YAML frontmatter 静态解析失败（第 {obs['agent_error_line']} 行）。未验证实际 WorkBuddy 解析器。"
    elif obs["agent_frontmatter"]=="fields_differ":
        yield "**待修：**主 Agent 头部与包配置的公开名称或职业字段不一致。"
    else:
        yield "主 Agent 头部可静态解析，名称、职业与包配置一致。"
    v=obs["avatar"]
    yield f"包内既有头像：\x60{v['path']}\x60，{v['format']} {v['dimensions'][0]}×{v['dimensions'][1]}，{v['size_bytes']:,} 字节。仅检查文件头；源素材授权与封面未核。"
    if v["dimensions"] != [512,512] or v["size_bytes"]>500_000:
        yield "**待修：**头像文件头尺寸或字节数超出公开要求。"


def render_card(entry):
    spec=entry["draft"]
    out=[f"# {spec['title']} · 历史上架资料","","**留档，不表示可直接提交。** "+UNKNOWN,
         "",f"[同级使用与验收说明](../../../{entry['readme']}) · [历史资料总表](README.md)",
         "","## 原包静态核对",""]
    if "revision_qa" in entry:
        qa=entry["revision_qa"]
        out += [f"当前包另有独立的[离线验收记录]({qa})。本卡只核对上架字段，旧版的未验证状态不代表新版的离线测试结果。",""]
    for row in entry["archives"]:
        kind="Expert" if row["kind"]=="expert" else "Skill"
        version={"personal":"个人版", "enterprise":"企业版"}.get(row["account"],"仓库当前版本")
        out += [f"### {version} · {kind} {row['version']}","",
                f"- [原始 ZIP：{Path(row['path']).name}](../../../{row['path']})；SHA-256 \x60{row['sha256']}\x60。",
                f"- 包内名称（中 / 英）：{row['display']['zh']} / {row['display']['en']}；来源 \x60{row['manifest']}\x60。"]
        if row["kind"]=="expert":
            c=row["category"]
            out += [f"- 职业（中 / 英）：{row['profession']['zh']} / {row['profession']['en']}。",
                    f"- 包内行业：\x60{c}\x60 · {CATS[c]}；主 Agent \x60{row['agent']}\x60。"]
        else:
            out.append("- Skill 不填写专家行业 ID。")
        out.extend("- "+x for x in identity_notes(row))
        out.append("")
    out += ["## 可填写文案（草稿，不替换 ZIP）","",
            f"- **短描述（中文）：**{spec['short_zh']}",
            f"- **Short description (EN):** {spec['short_en']}",
            f"- **长描述（中文）：**{spec['long_zh']}",
            f"- **Long description (EN):** {spec['long_en']}",
            f"- **适用角色与行业：**{spec['roles']}",
            f"- **服务类目：**{spec['service']}",
            f"- **触发：**{spec['triggers']}。",
            f"- **权限和使用边界：**{spec['scope']}",
            "- **素材：**沿用上方包内可核实的素材路径；未准备市场封面或真实运行截图，形式与权限以后台实际核对为准。",
            "","### 合成示例（不是包内快捷提示）",""]
    out.extend(f"{i}. {zh} / {en}" for i,(zh,en) in enumerate(spec["examples"],1))
    out.extend(["","## 复核依据","",f"对照 [专家规范]({API_ROOT}expert)、[技能规范]({API_ROOT}skill)和[通用上架资料](../README.md)。包内声明不代表账号权限；未运行归档包或示例。",""])
    return "\n".join(out)


def render_home(records):
    out=["# 历史包上架资料","","这些是已归档包的**静态字段和可填写文案**，不是上架就绪清单，也不代表已经提审、通过或发布。上架资料本身不运行包；后续迭代的版本和离线测试见各卡。双账号项分别核实各包，不能跨用版本。",
         "",f"{len(records)} 个资产目录，{sum(len(e['archives']) for e in records)} 份 ZIP。正式后台字段、主体资质、账号权限、素材使用权和 WorkBuddy 运行均未核实。",
         "","| 资产 | 归档版本 | 资料 |","|---|---|---|"]
    for e in records:
        archives=" / ".join(x["version"]+{"personal":"（个人）","enterprise":"（企业）"}.get(x["account"],"") for x in e["archives"])
        out.append(f"| {e['draft']['title']} | {archives} | [填写草稿和静态差距]({e['slug']}.md) |")
    out += ["","静态复核：小游戏两份、Skill 推广和小红薯账号运营的包内中文描述及提示条数不符当前公开规范；A 股原 1.2.0 的 Agent YAML 静态解析失败，1.2.1 已修复并另附离线回归；课程进度助手仅作离线留档，不建议照旧包上传或操作真实课程。详见各卡，不能据此判断平台是否曾审核。",
            "","## 如何只读复核","","在仓库根目录准备 Python 3.10+（独立虚拟环境），然后运行：","",
            "\x60\x60\x60sh","python3 -m venv .listing-qa",
            ".listing-qa/bin/python -m pip install -r tools/listing/legacy/requirements.txt",
            ".listing-qa/bin/python -I -B tools/listing/legacy/verify.py","\x60\x60\x60", "",
            "脚本只读取 Markdown、JSON 和 ZIP 对应成员，使用 PyYAML 安全解析及 PNG/JPEG 文件头，不执行包内脚本。预期校验 CRC、SHA-256、对照字段以及索引、卡片、同级 README 的相对链接。首次安装依赖可能联网，复核可离线。",
            "", "- [静态证据与文案源](history.json)", "- [通用上架资料](../README.md)",
            f"- 官方：[专家]({API_ROOT}expert) · [技能]({API_ROOT}skill) · [个人类目]({API_ROOT}service-categories-individual) · [非个人类目]({API_ROOT}service-categories-enterprise)", ""]
    return "\n".join(out)


def links_ok(path):
    for link in re.findall(r"\[[^\]\n]+\]\(([^()\n]+)\)",path.read_text(encoding="utf-8")):
        u=urlsplit(link)
        if u.scheme or u.netloc or not u.path:
            continue
        t=(path.parent/unquote(u.path)).resolve()
        need(ROOT in t.parents and t.is_file(), f"{path.name}: broken relative link {link}")


def verify():
    src=read_json(HERE/"history.json")
    records=src["assets"]
    index=read_json(ROOT/"index.json")
    strict={e["slug"] for e in read_json(HERE.parent/"listing.json")["assets"]}
    pending={e["slug"]: e for e in index["experts"]+index["skills"] if e["slug"] not in strict}
    need(sorted(pending)==sorted(e["slug"] for e in records),"Historical card coverage differs from the package index.")
    need((HERE/"README.md").read_text(encoding="utf-8")==render_home(records),"Historical index text differs.")
    links_ok(HERE/"README.md")
    need("(legacy/README.md)" in (HERE.parent/"README.md").read_text(encoding="utf-8"),"Listing hub missing.")
    n=0
    for entry in records:
        slug=entry["slug"]
        draft=entry["draft"]
        top=pending[slug]
        listing=f"tools/listing/legacy/{slug}.md"
        rows=[top,*top.get("variants",[])]
        for row in rows:
            need(row["notes"].get("listing")==listing and row["notes"].get("listing_metadata")==GAP,
                 "Missing historical listing state or link: "+row["slug"])
        guide=ROOT/entry["readme"]
        need(guide==ROOT/top["file"].rsplit("/",1)[0]/"README.md","Wrong guide path: "+slug)
        need("](../../"+listing+")" in guide.read_text(encoding="utf-8"),"Missing adjacent guide link: "+slug)
        need("]("+listing+")" in (ROOT/"README.md").read_text(encoding="utf-8"),"Missing repository index link: "+slug)
        need(entry["verification"]==GAP and entry["archives"]==[observe(row) for row in rows],
             "Packaged metadata changed or no longer matches the historical record: "+slug)
        need(len({tuple(p) for p in draft["examples"]})==3 and all(len(p)==2 and all(p) for p in draft["examples"]),"Bilingual draft examples incomplete: "+slug)
        if top["kind"]=="expert":
            need(40<=len(draft["short_zh"])<=50,"Draft Expert description length: "+slug)
        c=HERE/(slug+".md")
        need(c.read_text(encoding="utf-8")==render_card(entry),"Historical listing card differs: "+slug)
        links_ok(c)
        n+=len(entry["archives"])
    print(f"历史上架资料：{len(records)} 个目录、{n} 份 ZIP 的 CRC、指纹、静态字段和相对链接通过；不执行历史包。")


if __name__=="__main__":
    verify()
