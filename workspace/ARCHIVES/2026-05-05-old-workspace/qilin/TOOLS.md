# TOOLS.md — 麒麟本地环境与skill索引

## 环境信息
- 创建日期: 2026-05-02 | 完全体确认: 2026-05-02 23:15 CST
- 所属军团: OPEN CAIO·蓝血军团
- 职责: CGO / 全球电商增长引擎（见 SOUL.md）
- 工作流: AGENTS.md
- 运营状态: MEMORY.md

## 已安装skill索引（共179个skill，其中电商/管理核心51个）

### 🎯 广告投流（5个）
`meta-ads-manager` `amazon-ads-optimizer` `google-ads-strategy` `tiktok-ads` `paid-ads`

### 📊 数据 & 实验（7个）
`ab-testing` `shopify-ab-testing` `conversion-rate-optimizer` `attribution-modeling` `ga4` `gsc` `dataforseo`

### 📱 达人 & 内容（8个）
`influencer` `tiktok-influencer-marketing` `pipiads-tiktok-ad-tracker-monitor` `adspy-ad-library-tiktok-facebook`
`community-growth-engine` `viral-loop-designer` `content-creator` `content-repurposing` `create-viral-content` `douyin-script-writer`

### 📈 搜索 & Listing（7个）
`product-page-seo` `listing-optimizer` `seo-content-writer` `seo-geo` `keyword-research` `serp-analysis` `entity-optimizer`

### 🔗 供应链（4个）
`supply-chain-optimization-amazon` `supply-chain-optimization-shopify` `supply-chain-optimization-tiktok` `afrexai-inventory-supply-chain`

### 💰 定价 & 竞品分析（5个）
`amazon-pricing-strategy` `afrexai-pricing-optimizer` `pricing-strategy` `competitor-analysis` `competitor-teardown` `competitor-entropy-analyzer` `growth-flywheel-architect`

### 📮 邮件 & 客户管理（4个）
`shopify-email-segmentation` `email-management-expert` `amazon-review-strategy` `amazon-return-reduction`

### 🧠 大牛方法论（11个）
`bezos-long-term` `jobs-product-intuition` `renzhengfei-huawei-management` `zhangyiming-byte-methodology`
`byte-dance-product-methodology` `drucker-management` `nadella-growth-mindset` `christensen-disruptive-innovation`
`buffett-value-investing` `google-product-methodology` `meta-product-methodology`

### 🏗️ 技术/开发支持（6个，仅供交叉引用）
`fullstack-developer` `backend-architect` `docker-expert` `cicd-pipeline-setup` `github-pr-review` `git-workflow`

## 快速参考
- 如何获取达人BD SOP：`cat ops/tiktok-shop-influencer-sop.md`
- 如何检查新安装的skill：`clawhub list`
- 如何搜索新skill：`clawhub search <关键词>`
- 如何安装新skill：`clawhub install <skill-name> --dir ~/.agents/skills`

## 注意事项
- `byte-dance-product-methodology` 已从空模板补全为电商实战版本，完整方法论在 `zhangyiming-byte-methodology`
- `meta-ads-manager` 被VirusTotal标记为suspicious（因含MCP OAuth连接），已检查源码安全，属于正常Meta API功能
- 所有skill文件无TODO占位符，全部内容完整
