# GitHub 本机使用方案（已实测 2026-12-15）

## 一、诊断结论（本机实测，无代理软件）

| 通道 | 直连结果 | 处理办法 |
|---|---|---|
| 网页 github.com | 200 通 | 浏览器直接打开 |
| API api.github.com | 200 通 | GitHub 插件（OAuth）可用 |
| 代码压缩包 codeload.github.com | 200 通 | 网页 Download ZIP / 命令下载 |
| raw.githubusercontent.com（单个源文件） | SSL 阻断 | 加 gh-proxy.com 前缀 |
| git clone / fetch（HTTPS） | 直连不稳 | 已配 gh-proxy.com 镜像前缀自动改写 |
| git push（写） | 原生 HTTPS 超时、只读代理不转发认证 | **已走 SSH 22 端口免密打通，可直接 git push** |

本机未运行任何 HTTP/SOCKS 代理，系统代理与环境变量代理均为空；以上为无代理条件下的可用通道。

## 二、已完成的本机配置

- 安装 Git 2.56.1（winget），路径 `C:\Program Files\Git\cmd\git.exe`，新开终端即可用 `git`。
- 全局配置：
  - user.name = 666123335，user.email = 1574466598@qq.com
  - `https://github.com/` 自动改写为 `https://gh-proxy.com/https://github.com/`（HTTPS 克隆/拉取走代理）
  - `https://raw.githubusercontent.com/` 自动改写为 `https://gh-proxy.com/https://raw.githubusercontent.com/`
  - `http.sslBackend = openssl`
  - `core.sshCommand = "C:/Program Files/Git/usr/bin/ssh.exe"`
- SSH 免密：已生成无密码 ed25519 密钥对（`~/.ssh/id_ed25519` / `.pub`），公钥已添加到 GitHub 账号；`~/.ssh/config` 指定 IdentityFile。

## 三、各场景用法

### 1. 浏览 / 查看仓库
浏览器直接访问 https://github.com ；打不开时换镜像站 https://kkgithub.com 。

### 2. 克隆仓库
HTTPS（已配镜像，直接用原地址）：
```
git clone https://github.com/用户名/仓库名.git
```
或 SSH（22 端口直连，已免密，推荐用于自有仓库）：
```
git clone git@github.com:用户名/仓库名.git
```

### 3. 拉取更新
```
git pull
```

### 4. 下载单个 raw 源文件（浏览器）
直连 raw 被阻断，手动加前缀：
```
https://gh-proxy.com/https://raw.githubusercontent.com/用户名/仓库名/分支/文件路径
```

### 5. 下载整个仓库 ZIP
- 网页：仓库页面 Code → Download ZIP；
- 命令（codeload 直连通）：
```
https://codeload.github.com/用户名/仓库名/zip/refs/heads/分支名
```
或经代理：
```
https://gh-proxy.com/https://codeload.github.com/用户名/仓库名/zip/refs/heads/分支名
```

### 6. 推送写回（git push）—— 已打通
自有仓库 remote 用 SSH 形式 `git@github.com:用户名/仓库名.git`，已免密，直接：
```
git add .
git commit -m "message"
git push origin main
```
SSH 22 端口直连可达，公钥已授权，无需代理、无需输入密码。
> 说明：只读代理 gh-proxy.com 不转发认证，不能用于 push；HTTPS push 若日后要用，需挂支持转发的代理并配置 `http.proxy`，当前统一走 SSH。

## 四、备用镜像（gh-proxy.com 失效时替换）
- https://gh-proxy.com （当前可用，克隆/raw/zip）
- https://githubfast.com （403 备用）
- https://gitclone.com （克隆镜像，单仓库偶发 502）

## 五、验证记录
- 克隆公开仓库 octocat/Hello-World 成功，README 内容 "Hello World!"。
- 克隆自有公开仓库 666123335/gravity-dam-blender 成功。
- raw 经代理 200，直连 raw SSL 失败，对比确认。
- SSH `ssh -T git@github.com` 返回 `Hi 666123335!`，认证成功。
- 本地 commit 后 `git push origin main` 成功（`1a97ac5..e296e7e`），fetch/pull 同步一致。
