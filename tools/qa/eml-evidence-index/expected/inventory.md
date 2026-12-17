# 本地 EML 清点和证据索引

输入 5 个文件；字节重复 1、已清点 2、需复核 2。

## E001 · 已清点
- 原件 SHA-256：f260ca8473b6f04a0d88b97d8fee93929f5b8b776bf7e5e3e56383aa4c752af8；862 字节。
- MIME 1：容器 / mixed
- MIME 1.1：容器 / alternative
- MIME 1.1.1：正文类型 / plain_text
- MIME 1.1.2：正文类型 / html
- MIME 1.2：附件 / pdf

## E002 · 已清点
- 原件 SHA-256：6336c9e7e165649d093206612d144ec9db2f7f22d47eb25b9682d5256c5e6011；683 字节。
- 回复线索：E001（in_reply_to）。
- MIME 1：容器 / related
- MIME 1.1：正文类型 / html
- MIME 1.2：内嵌资源 / image

## E003 · 需复核
- 原件 SHA-256：c657e4daed5d88e50a2b6975e75fa0a20c5059da8f86e72cb9c5e937168edc46；848 字节。
- 复核信号：扩展名与声明 MIME 不一致, 附件名疑似路径或异常, 附件 Base64 编码格式异常。
- MIME 1：容器 / mixed
- MIME 1.1：正文类型 / plain_text
- MIME 1.2：转发邮件 / forwarded_email
- MIME 1.2.1：容器 / mixed
- MIME 1.2.1.1：正文类型 / plain_text
- MIME 1.2.1.2：附件 / plain_text / 扩展名与声明 MIME 不一致, 附件名疑似路径或异常, 附件 Base64 编码格式异常

## E004 · 需复核
- 原件 SHA-256：b041e3c5b481e63168fc259c1d00321c5c1dd4a4140240f7b3d0987255745ae2；330 字节。
- 复核信号：附件没有文件名, 分隔结构缺结束标记, 邮件头未给日期。
- MIME 1：容器 / mixed / 分隔结构缺结束标记
- MIME 1.1：附件 / binary / 附件没有文件名

## E005 · 字节重复
- 原件 SHA-256：f260ca8473b6f04a0d88b97d8fee93929f5b8b776bf7e5e3e56383aa4c752af8；862 字节。
- 与 E001 字节相同（按 SHA-256 比对）；该原件已清点。

## 范围

- 仅索引明确列出的本地 EML，按传入顺序用 E001 等编号。
- 不会输出路径、邮箱、主题、Message-ID、正文、原始附件名或载荷；不读取附件正文、无网络。
- MIME 类型/邮件头均可不准确。回复关联只是文件头线索，不证明发件人、真实性、时序、合规或可外发。
- SHA-256 用于检查原文件字节一致，不是匿名化保证或法律证据鉴定。
