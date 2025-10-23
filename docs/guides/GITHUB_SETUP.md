# GitHub 推送指南

## 方法 1：使用 GitHub Web 界面创建仓库（推荐）

### 步骤 1：在 GitHub 上创建新仓库

1. 访问 https://github.com/new
2. 填写仓库信息：
   - **Repository name**: `pydis`
   - **Description**: `生产级 Redis 实现 - Python 3.12 + asyncio 教学项目`
   - **Public** 或 **Private**（根据你的需求）
   - **不要**勾选 "Add a README file"（我们已经有了）
   - **不要**勾选 "Add .gitignore"（我们已经有了）
   - **不要**选择 License（我们已经有了）
3. 点击 **Create repository**

### 步骤 2：推送本地代码到 GitHub

复制 GitHub 显示的命令，或使用以下命令：

```bash
# 添加远程仓库（替换 YOUR_USERNAME 为你的 GitHub 用户名）
git remote add origin https://github.com/YOUR_USERNAME/pydis.git

# 推送代码到 main 分支
git push -u origin main
```

如果你使用 SSH：
```bash
git remote add origin git@github.com:YOUR_USERNAME/pydis.git
git push -u origin main
```

### 步骤 3：验证推送

访问 https://github.com/YOUR_USERNAME/pydis 确认代码已上传。

## 方法 2：使用 GitHub CLI（gh）

如果你安装了 GitHub CLI：

```bash
# 创建仓库并推送（一步完成）
gh repo create pydis --public --source=. --remote=origin --push

# 或者创建私有仓库
gh repo create pydis --private --source=. --remote=origin --push
```

## 后续推送

以后修改代码后，使用以下命令推送：

```bash
# 查看修改
git status

# 添加修改的文件
git add .

# 提交
git commit -m "描述你的修改"

# 推送到 GitHub
git push
```

## 常见问题

### Q: 推送时要求输入用户名和密码？

A: GitHub 已不支持密码认证，需要使用以下方式之一：

1. **使用 Personal Access Token (推荐)**
   - 访问 https://github.com/settings/tokens
   - 点击 "Generate new token (classic)"
   - 选择权限：repo（全部勾选）
   - 生成 token 并保存
   - 推送时使用 token 作为密码

2. **使用 SSH 密钥**
   ```bash
   # 生成 SSH 密钥
   ssh-keygen -t ed25519 -C "your_email@example.com"

   # 添加到 ssh-agent
   eval "$(ssh-agent -s)"
   ssh-add ~/.ssh/id_ed25519

   # 复制公钥并添加到 GitHub
   cat ~/.ssh/id_ed25519.pub
   # 访问 https://github.com/settings/keys 添加

   # 更改远程 URL 为 SSH
   git remote set-url origin git@github.com:YOUR_USERNAME/pydis.git
   ```

### Q: 推送时出现 "rejected" 错误？

A: 可能是远程有你本地没有的提交。使用：

```bash
# 拉取远程更改
git pull origin main --rebase

# 再次推送
git push origin main
```

### Q: 如何更改远程仓库 URL？

```bash
# 查看当前远程
git remote -v

# 更改 URL
git remote set-url origin NEW_URL
```

## 推荐的 README Badge

推送后，可以在 README.md 开头添加以下 badges：

```markdown
![Python Version](https://img.shields.io/badge/python-3.12+-blue.svg)
![License](https://img.shields.io/badge/license-MIT-green.svg)
![Status](https://img.shields.io/badge/status-active-success.svg)
![Code Style](https://img.shields.io/badge/code%20style-black-000000.svg)
```

## 设置 GitHub Pages（可选）

如果想创建项目网站：

1. 在仓库设置中找到 "Pages"
2. Source 选择 "Deploy from a branch"
3. Branch 选择 "main" 和 "/docs" 或 "/"（根目录）
4. 点击 Save

## 启用 GitHub Actions（可选）

创建 `.github/workflows/test.yml` 来自动运行测试：

```yaml
name: Tests

on: [push, pull_request]

jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      - uses: actions/setup-python@v4
        with:
          python-version: '3.12'
      - name: Install uv
        run: curl -LsSf https://astral.sh/uv/install.sh | sh
      - name: Install dependencies
        run: uv sync
      - name: Run tests
        run: uv run pytest tests/ -v
```

## 下一步

推送成功后：

1. ✅ 添加项目描述和标签（tags）
2. ✅ 设置 GitHub Topics（python, redis, asyncio, educational）
3. ✅ 创建第一个 Release
4. ✅ 邀请其他开发者协作
5. ✅ 分享项目给社区

---

🎉 祝贺你！你的项目即将在 GitHub 上与世界分享！
