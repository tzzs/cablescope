# Changelog

## [1.0.0](https://github.com/tzzs/cablescope/compare/v0.6.2...v1.0.0) (2026-12-19)


### ⚠ BREAKING CHANGES

* **kit:** CableKit 公开 API 变更——服务协议与 `CableMonitor` 去掉 `throws`，`PowerSnapshot.adapterAmperageMA` 改名 `batteryAmperageMA`， `ChargingBottleneck` 枚举取值调整为 notConnected/paused/chargingWithinContract/ cableLikelyLimited/unknown。

### Bug Fixes

* **ci:** 避免分层检查扫描失败时误报通过 ([d172029](https://github.com/tzzs/cablescope/commit/d17202930b58f446f0646ed54a973ae332c3a4c1))
* **ci:** 避免分层检查扫描失败时误报通过 ([16ef97b](https://github.com/tzzs/cablescope/commit/16ef97be199f14d7707cf540320fd31ac9412672))
* **release:** verify the widget inside the published DMG ([9dcfe76](https://github.com/tzzs/cablescope/commit/9dcfe76fb38ea137faf996a29bf4737e8445c0c4))
* **release:** verify the widget inside the published DMG ([fa0fbb1](https://github.com/tzzs/cablescope/commit/fa0fbb199846fb6d9291faabca4ab3e1512719f3))


### Code Refactoring

* **kit:** 收敛充电功率量纲与 5A 证据链，清理服务契约 ([#24](https://github.com/tzzs/cablescope/issues/24)) ([36aa183](https://github.com/tzzs/cablescope/commit/36aa1833b8614ed1732d9bb099c61273fbec4d07))

## [0.6.2](https://github.com/tzzs/cablescope/compare/v0.6.1...v0.6.2) (2026-10-18)


### Bug Fixes

* **app:** MAS 商店版隐藏吞吐实测区块，沙盒下测速必然失败 ([668f0ff](https://github.com/tzzs/cablescope/commit/668f0ff4a82cf2c4defe3c370c9f59bdd028b3d9))

## [0.6.1](https://github.com/tzzs/cablescope/compare/v0.6.0...v0.6.1) (2026-10-18)


### Bug Fixes

* **ci:** release-please 守卫前补 checkout，脚本与历史在浅克隆下不可用 ([afe65b4](https://github.com/tzzs/cablescope/commit/afe65b4308d2e91019b6d2fdcd38c56b987ec52e))

## [0.6.0](https://github.com/tzzs/cablescope/compare/v0.5.1...v0.6.0) (2026-10-18)


### Features

* **app:** 登录时启动 + 启动弹窗按偏好 + 设置页合并为「通用 / 通知」两页 ([e25348d](https://github.com/tzzs/cablescope/commit/e25348da25b3cf42f1e63ac718ddbb6e5086ed00))
* **app:** 通知说清是哪个口、按端口限流分组，小组件随插拔/充电即时刷新 ([00a9b7a](https://github.com/tzzs/cablescope/commit/00a9b7af607d14dbe467f131c2eb3fdf6cd5c963))
* **app:** 更新提示识别 Homebrew 安装渠道，新增可选的每日自动检查 ([ed0cef0](https://github.com/tzzs/cablescope/commit/ed0cef0f6486c22455a389380c83b9e0a01f3190))
* **cli:** CLI 全量中英双语，帮助与提示按实际命令名展示 ([1763cb2](https://github.com/tzzs/cablescope/commit/1763cb254fceb44676ee62b38de38240508f9b2a))
* **app:** 测速卷列表随 U 盘/移动硬盘挂载与卸载自动刷新 ([0eca7e8](https://github.com/tzzs/cablescope/commit/0eca7e8676718844c7f4f3fc8293e12f7c056445))
* **app:** 体验与本地化全面审查：登录启动、通知增强、CLI 双语、英文复数与多处 i18n 修复 ([2795753](https://github.com/tzzs/cablescope/commit/2795753836918635948f3f5e2ed785dbc0f3414a))

### Bug Fixes

* **app:** 日期改按 App 语言格式化，e-marker 提示不再用全角分号拼接 ([f4605d9](https://github.com/tzzs/cablescope/commit/f4605d966892f74b204419bb8e63802f768b63da))
* **i18n:** 英文复数改用 stringsdict，拼接片段合成整句 key，统一术语 ([b70c4b8](https://github.com/tzzs/cablescope/commit/b70c4b855850e3c0791f475af043a4434ec23e1e))
* **app:** 登录项 .notFound 不再判为不可用，设置页高度按实测收紧 ([7d9618e](https://github.com/tzzs/cablescope/commit/7d9618e41b9150a47fce27b01908ca2d5ca61514))
* **app:** 商店版去掉自带的检查更新入口 ([a565e21](https://github.com/tzzs/cablescope/commit/a565e210247a85dfc170f2d188fac9405deb729d))
* **i18n:** 窗口标题栏按 App 语言显示并实时切换，检查脚本拦截死条目 ([e902dc4](https://github.com/tzzs/cablescope/commit/e902dc4654e8c728c3a84af6069667f2c0ad0cdb))

### Performance Improvements

* **app:** 功率历史拆成独立观察对象，每秒采样不再让整个窗口重新求值 ([32568de](https://github.com/tzzs/cablescope/commit/32568deed261469767de0da316f5d5974eeee4fc))

### Documentation

* README 双语同步新功能与 CLI 语言说明，路线图补 M11 ([d477fbd](https://github.com/tzzs/cablescope/commit/d477fbd315536fc1b54e8d922fc6e328a3eede4a))
* **app:** InfoChip 注释改为推荐整句插值，不再引导 Text + Text 拼接 ([e201b4e](https://github.com/tzzs/cablescope/commit/e201b4e57e0ba87224c6f9b66589001544810997))

## [0.5.1](https://github.com/tzzs/cablescope/compare/v0.5.0...v0.5.1) (2026-10-09)


### Bug Fixes

* **kit:** 修复 exFAT 卷测速误报空间不足 ([#18](https://github.com/tzzs/cablescope/issues/18)) ([87a9862](https://github.com/tzzs/cablescope/commit/87a9862fadd318ced21b9246d38666f904e9f732))

## [0.5.0](https://github.com/tzzs/cablescope/compare/v0.4.1...v0.5.0) (2026-09-20)


### Features

* **build:** 一行安装脚本 + formula macOS 依赖语法修复 ([e073515](https://github.com/tzzs/cablescope/commit/e073515210cd109701f18e9e944346baed13cd7f))
* **build:** 一行安装脚本 + Release 随附 DMG sha256 校验文件 ([85c9e36](https://github.com/tzzs/cablescope/commit/85c9e36ab0cbc5f12a792085edb83b21a4779ca6))


### Bug Fixes

* **build:** formula 的 macOS 版本依赖改用符号语法 ([04c9c86](https://github.com/tzzs/cablescope/commit/04c9c865528a7956d03887d02d91a1581ba76155))

## [0.4.1](https://github.com/tzzs/cablescope/compare/v0.4.0...v0.4.1) (2026-09-20)


### Bug Fixes

* **test:** 只读目录测速用例显式钉死 locale，消除英文 CI 上的非确定性断言 ([ada4658](https://github.com/tzzs/cablescope/commit/ada46585e368e40ddf4f80e30a2036985786d8cd))
* 修复切换语言后部分界面仍显示中文 ([99c7ba8](https://github.com/tzzs/cablescope/commit/99c7ba83d8f723776d9e069b252ba3e08a9a0dc6))
* 修复切换语言后部分界面仍显示中文 ([9dd582f](https://github.com/tzzs/cablescope/commit/9dd582ffc36083e45b902f155ae858bdbc272887))

## [0.4.0](https://github.com/tzzs/cablescope/compare/v0.3.0...v0.4.0) (2026-09-20)


### Features

* **build:** 新增 App 的 Homebrew formula，源码构建绕开公证依赖 ([ba87dfd](https://github.com/tzzs/cablescope/commit/ba87dfd46bf58766718015be0387568da7589048))
* **build:** 新增 App 的 Homebrew formula，源码构建绕开公证依赖 ([fc8cac2](https://github.com/tzzs/cablescope/commit/fc8cac23d19eba867d96e26a9c9db2a94a2ea976))

## [0.3.0](https://github.com/tzzs/cablescope/compare/v0.2.1...v0.3.0) (2026-09-19)


### Features

* **build:** 发布流水线改名 Publish，新增手动补发入口与未公证提示 ([a1f91ed](https://github.com/tzzs/cablescope/commit/a1f91ed14b663c1f1e01e7a7ba8aa5efad6f6274))
* **build:** 发布流水线改名 Publish，新增手动补发入口与未公证提示 ([2eba35b](https://github.com/tzzs/cablescope/commit/2eba35b832028634cc34e5928696aef846e410b1))
* **build:** 新增 CLI 的 Homebrew formula，App 与 CLI 分作两个独立包 ([488f89a](https://github.com/tzzs/cablescope/commit/488f89a645f3ee4a26e6e3c100dd218673f77b73))
* **build:** 新增 CLI 的 Homebrew formula，App 与 CLI 分作两个独立包 ([25f096f](https://github.com/tzzs/cablescope/commit/25f096f1d6b64a7a38c98627c823b438025569eb))


### Bug Fixes

* **build:** 手动补发路径加两道护栏 ([84b0121](https://github.com/tzzs/cablescope/commit/84b01218636e10191f4e983e35c0d7331abf315e))
* **build:** 手动补发路径加两道护栏，避免降级 tap 与缺模板时炸掉 ([9ef504e](https://github.com/tzzs/cablescope/commit/9ef504e64838e411741d5e072d71dff0a6ded7c7))

## [0.2.1](https://github.com/tzzs/cablescope/compare/v0.2.0...v0.2.1) (2026-09-19)


### Bug Fixes

* **build:** 修复发版链路断点，release-please 恢复打 tag 与建 Release ([16a4a58](https://github.com/tzzs/cablescope/commit/16a4a5887b7ea9ebd54a45a4f1d702f9fefe1e97))
* **build:** 修复发版链路断点，release-please 恢复打 tag 与建 Release ([ff09b5e](https://github.com/tzzs/cablescope/commit/ff09b5e516ecaada6a8034f4465195a92eebb7c1))

## [0.2.0](https://github.com/tzzs/cablescope/compare/v0.1.0...v0.2.0) (2026-09-17)


### Features

* **app:** CableScope macOS 菜单栏应用与打包脚本 ([baaee16](https://github.com/tzzs/cablescope/commit/baaee16f4a74ef0e2ff58229b38f26f1568449ba))
* **app:** 主窗口工具栏化、菜单勾选项统一、状态栏品牌图标 ([87f8d5a](https://github.com/tzzs/cablescope/commit/87f8d5a5631faaee302ee8c2593a08b712408de8))
* **app:** 会话详情页身份信息分层展示、PD 档位组件复用、Dock 图标显示开关 ([16da4fb](https://github.com/tzzs/cablescope/commit/16da4fbecfe7d4eb554d21750272de5feea973be))
* **app:** 吞吐实测接入菜单栏 App，文档过期描述清偿 ([1fa074e](https://github.com/tzzs/cablescope/commit/1fa074ec4a3ef8c9f8f9497660de4711c3d3a09b))
* **app:** 多线缆 UI、端口/诊断/PD 档位接入、插拔通知、检查更新 ([471ed01](https://github.com/tzzs/cablescope/commit/471ed0105e959c122fc5e03e68459dc089fe22ea))
* **app:** 雷雳设备按拓扑深度缩进（详情区与 CLI pretty 同步） ([ec9b949](https://github.com/tzzs/cablescope/commit/ec9b949ebc04095c05bace4646e9b2983ebf9d9f))
* **build:** add release-please for automated version PRs and tagging ([4c91671](https://github.com/tzzs/cablescope/commit/4c91671a5931fbc7b238b8bad929dcf393dc1fe8))
* **build:** add release-please for automated version PRs and tagging ([09d6c71](https://github.com/tzzs/cablescope/commit/09d6c71f5ef400dda75743f2861958570f6fb682))
* **build:** 发版自动同步 Homebrew cask 到独立 tap 仓库 ([10de3d9](https://github.com/tzzs/cablescope/commit/10de3d97d24fbaeba541e13e76de9ada555b7d85))
* **cablekit:** IOKit 适配层、快照流与线缆评级引擎 ([27f71c9](https://github.com/tzzs/cablescope/commit/27f71c920b46539764525b82ced6a07732607ec2))
* **cli:** CableScopeCLI 命令行工具 ([0ccb8a8](https://github.com/tzzs/cablescope/commit/0ccb8a8d89f1d4e1e263b7bc9183ea95fe7d735b))
* **cli:** pretty/watch/rating 接入端口数据，新增 throughput 子命令 ([ff596a9](https://github.com/tzzs/cablescope/commit/ff596a9c0b7912cfe7ff4e1c4e41506bb602b747))
* DisplayPort 传输节点直读，外接显示器精确归属到线缆卡片 ([779091e](https://github.com/tzzs/cablescope/commit/779091e46794e57fbcd9de8e0c887cef25b28d13))
* **kit:** IOKit 属性检查器同类名条目按端口序号消歧 ([d1d6064](https://github.com/tzzs/cablescope/commit/d1d60642c7edda8f562bef64e0fb6a26eac304bb))
* **kit:** USB-C 端口控制器直读数据层 + 充电诊断 + 评级存储统一 ([af4243b](https://github.com/tzzs/cablescope/commit/af4243b791ecb0e00a52129fb825bc8214af255d))
* **kit:** VID 厂商目录、e-marker 可信度信号、雷雳代际、吞吐测速 ([15678ba](https://github.com/tzzs/cablescope/commit/15678baa5e89d979709b537f1db270654c91a502))
* **kit:** 雷雳 120G 非对称代际修复与设备拓扑深度字段 ([f5877f5](https://github.com/tzzs/cablescope/commit/f5877f5abd0228bc1f847c532ba7dc868b6450c4))
* **widget:** CableScope 桌面小组件 ([01df6ec](https://github.com/tzzs/cablescope/commit/01df6ec11f5c0ccc44e0d877bfc10b5135e640a4))
* 设置页 + 语言/主题切换 + 线缆变化通知扩展 ([0f10863](https://github.com/tzzs/cablescope/commit/0f10863f4208137b416f9b9c34a31e7430a66fd2))


### Bug Fixes

* **app:** 主窗口工具栏充电状态图标化，与操作按钮对齐 ([1c96a3f](https://github.com/tzzs/cablescope/commit/1c96a3f65183a28af2a5a6574970326ccc2e318e))
* **app:** 主窗口工具栏移除充电状态图标 ([354bccf](https://github.com/tzzs/cablescope/commit/354bccfb12b62ab91daab9a99f21a013d6a403e6))
* **app:** 启动时自动呈现主窗口 ([7b536b5](https://github.com/tzzs/cablescope/commit/7b536b53474eceace689ba8b0df8072185f52204))
* **app:** 工具栏图标配色统一、主窗口加设置入口、去掉设置的省略号 ([f1f0550](https://github.com/tzzs/cablescope/commit/f1f055093733dacb367993652dd8a065ea30311c))
* **app:** 菜单项文字增加左右内边距，避免贴着高亮背景边缘 ([5178eb4](https://github.com/tzzs/cablescope/commit/5178eb4f8ecc4fd1db57ed402c7449fd72322dcc))
* **app:** 设置页按 HIG 规范重排，消除四周大片空白 ([7444fb5](https://github.com/tzzs/cablescope/commit/7444fb5f098647a1c2399b8709e2360bb5ae3892))
* **app:** 语言切换遗漏文案、通知授权提醒、未签名构建下的通知崩溃 ([3667b85](https://github.com/tzzs/cablescope/commit/3667b852a77d69414a366e9ddeca96a239ea3942))
* **kit:** Bundle.module 资源整体缺失时崩溃改为安全回退 ([2fb4f85](https://github.com/tzzs/cablescope/commit/2fb4f85b928e8827d190a17ee202c15adb0875a8))
* **kit:** CableKit 英文文案改用经典 .strings，不依赖 SwiftPM 编译 .xcstrings ([5401f72](https://github.com/tzzs/cablescope/commit/5401f7248e8e657ee10d4f1598a021817357cc56))
* **kit:** CI 工具链下资源 bundle 探测漏掉与 .xctest 同级路径 ([581e997](https://github.com/tzzs/cablescope/commit/581e9970bfb2565d80a12d728d7a4f9abfa0bd31))
* **kit:** CI 工具链下资源 bundle 探测漏掉与 .xctest 同级路径 ([9c60992](https://github.com/tzzs/cablescope/commit/9c60992db0ccc4df5a98b044b0fc5c51c8d3e32c))
* **kit:** 吞吐实测候选卷排除只读挂载卷，避免选中即报空间不足 ([c1cdc2e](https://github.com/tzzs/cablescope/commit/c1cdc2ed851379cc2cd756fdfeb4bdf6e3d8214c))
* SwiftPM 裸运行通知中心崩溃、打包脚本资源 bundle 缺失、构建告警清理（Swift 6 并发 + 过时 API） ([c0defcd](https://github.com/tzzs/cablescope/commit/c0defcd9574ff5d63cb3013bebbffe5f3f60df29))
