#!/usr/bin/env python3
"""Static snapshot and package acceptance queue; never run archived end-user code."""
import argparse
import json
from pathlib import Path
import runpy
import tempfile
from zipfile import ZipFile
import unittest

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
S = runpy.run_path(str(ROOT/'tools/sync_package.py'))
layouts = S['validate_skill_layout']

class Layout(unittest.TestCase):
    def valid(self, paths, ok):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'sample.zip'
            with ZipFile(p,'w') as z:
                for n in paths: z.writestr(n,'')
            if ok: layouts(p)
            else:
                with self.assertRaises(ValueError): layouts(p)
    def test_direct_root_and_two_levels(self):
        self.valid(['s/','s/SKILL.md','s/templates/','s/templates/A.txt'],True)
    def test_old_fixture_shape(self):
        self.valid(['s/SKILL.md','s/references/sample/A.txt'],False)
    def test_empty_nested_directory(self):
        self.valid(['s/SKILL.md','s/references/sample/'],False)
    def test_missing_skill(self):
        self.valid(['s/x.txt'],False)
    def test_two_roots(self):
        self.valid(['s/SKILL.md','t/README'],False)
    def test_invalid_paths(self):
        for path in ('s/../A.txt','s/./A','s//A','/s/SKILL.md','s/a\\b.txt'):
            with self.subTest(path=path): self.valid(['s/SKILL.md',path],False)
    def test_expert_names_at_platform_boundary(self):
        check=S['validate_expert_display_name']
        for name in ('Markdown链接核对','一'*15,'一'*13+'😀'):
            check({'displayName':{'zh':name}})
        for name in ('Markdown 交付链接核对专家','一'*16,'一'*14+'😀','   ',None):
            with self.subTest(name=name), self.assertRaises(ValueError):
                check({'displayName':{'zh':name}})
    def test_preflight_stops_before_copy_or_mutation(self):
        import types
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'candidate.zip'
            with ZipFile(p,'w') as z:
                z.writestr('skill/SKILL.md','test')
                z.writestr('skill/reference/deep/A.txt','test')
            with self.assertRaisesRegex(SystemExit,'目录层级超限'):
                S['cmd_sync'](types.SimpleNamespace(zip=str(p),kind='skill'),{})
            self.assertEqual(sorted(x.name for x in p.parent.iterdir()),['candidate.zip'])


def report():
    idx=json.loads((ROOT/'index.json').read_text())
    ledger=json.loads((HERE/'portfolio.json').read_text())
    rows={r['slug']:(group,r) for group in ('experts','skills') for r in idx[group]}
    assert set(ledger)==set(rows),'逐项维护清单缺少条目或含有未登记项目'
    skill_zips={ROOT/r['file'] for r in S['account_packages'](idx['skills'])}
    assert skill_zips==set((ROOT/'skills').glob('*/*.zip')),'发现未登记或缺失的 Skill ZIP'
    for z in sorted(skill_zips): layouts(z)
    total=sum(len(list(S['account_packages'](idx[k]))) for k in ('experts','skills'))
    lines=['# 现有专家与技能：迭代与验收','',
      f"当前登记 **{len(idx['experts'])} 个专家、{len(idx['skills'])} 个独立技能、{total} 份 ZIP**。同一专家的个人版、企业版分别留档。此页记录维护进度，不是平台上架、授权或全量功能测试证明。",'',
      '定时开发、优化与发布均暂停。选题和人工提报遵循[发布原则](market.md)。两个既有目录 `experts/ppt-studio-nqvexa`、`experts/game-production-expert-preview` 包括其全部版本与文件一律禁止修改；此处只记录状态。','',
      '规则：先复现原版，再从最终 ZIP 运行示例、正常及边界场景，确认不会泄露或改动输入；通过才逐项入库。未发现缺陷不随意升版本，另行标注桌面、线上接口及平台审核。','',
      '独立 Skill 的真实导入器已拒绝「根目录/二级目录/三级目录/文件」。归档在写入前同时检查文件和空目录，暂不把此限制套用到 Expert 的内置技能。公开结构示例：[WorkBuddy 官方 Skill 文档](https://open.workbuddy.cn/docs/skill)。','',
      '以下版本通过的**只是此处列明**的检查。验收点为建议或尚待补测，不是凭猜测认定的产品缺陷。项目链接进入当前版本说明。','']
    for group,label in (('experts','专家'),('skills','独立技能')):
        lines += ['## '+label,'','优先级 | 项目 | 维护状态 | 已发现的问题或验证范围 | 验收重点','---|---|---|---|---']
        for slug,(k,r) in sorted(rows.items(),key=lambda a:(ledger[a[0]]['priority'],a[0])):
            if group!=k: continue
            v=ledger[slug]; name=r.get('profession_zh') or r.get('display_name_zh') or slug
            link='../../'+group+'/'+slug+'/README.md'
            assert (HERE/link).is_file()
            parts=[v['priority'],f'[{name}]({link})',v['state'],v['evidence_or_scope'],v['acceptance']]
            lines.append(' | '.join(str(c).replace('|','\\|') for c in parts))
        lines+=['']
    expert_rows=list(S['account_packages'](idx['experts']))
    flags=[]
    for r in expert_rows:
        with ZipFile(ROOT/r['file']) as z:
            m=json.loads(z.read(next(n for n in z.namelist() if n.endswith('/.codebuddy-plugin/plugin.json'))))
        zh=m.get('displayName',{}).get('zh','')
        n=len(zh.encode('utf-16-le'))//2; desc=m.get('displayDescription',{}).get('zh','')
        issues=[]
        if not 1<=n<=15: issues.append(f'中文名称 {n}/15')
        if not 40<=len(desc)<=50: issues.append(f'中文描述 {len(desc)} 字（建议 40–50）')
        if len(m.get('quickPrompts',[]))!=3: issues.append(f"快捷提示 {len(m.get('quickPrompts',[]))} 条（规范 3）")
        if issues: flags.append(f"- `{r['file'].split('/')[-1]}`：{'；'.join(issues)}。")
    lines+=['## Expert 上架字段预检','',f'本地逐一核对 {len(expert_rows)} 份包中的中文展示名、描述及快捷提示。名称依据实际上传表单的 15 字上限，采用 UTF-16 计数；其他字段对照[官方专家文档](https://open.workbuddy.cn/docs/expert)。以下尚有偏差；没有偏差不代表平台已接收。','',*(flags or ['暂未发现上述字段偏差。']),'']
    lines += ['## 复核','',f'从仓库根目录运行 `python3 -I -B tools/maintenance/verify.py`。无网络、无账号；核对清单、全部 {len(skill_zips)} 份独立 Skill ZIP 的导入目录边界，并运行合成正反例。仅当已更改迭代清单或库存时，加 `--write` 更新此页。','']
    return '\n'.join(lines)

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--write',action='store_true')
    args=parser.parse_args()
    out=report(); dest=HERE/'README.md'
    if args.write: dest.write_text(out)
    elif dest.read_text()!=out: raise SystemExit('迭代页过期；先核对依据，再使用 --write 更新。')
    suite=unittest.defaultTestLoader.loadTestsFromTestCase(Layout)
    if not unittest.TextTestRunner(verbosity=2).run(suite).wasSuccessful(): raise SystemExit(1)
    print('全部当前独立 Skill ZIP、维护条目和文档链接已核对。未调用 WorkBuddy 平台。')
