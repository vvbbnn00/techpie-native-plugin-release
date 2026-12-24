# TechPie Native Plugin

TechPie Native Plugin 为 TechPie app 提供原生功能支持。这个包包含已编译好的原生库和调用入口，发布在产物仓库 `vvbbnn00/techpie-native-plugin-release`（默认分支 `main`）。

目前支持校园卡微信 / 支付宝 OpenID 登录。以后可以按需加入其他原生功能。

## 快速开始

### 引入方式

- Flutter（Dart / CocoaPods / OHOS）：在依赖配置中锁定产物仓库 `vvbbnn00/techpie-native-plugin-release` 的固定提交，按包名 `techpie_native_plugin` 引入。
- Apple Watch（Swift Package Manager）：从同一固定提交添加 Swift Package 依赖，选择产品 `TechPieNativePlugin`。

### 包名与模块名对照

对外包名、Swift 产品名和底层模块名不同，使用时注意区分：

| 用途 | 名称 |
| --- | --- |
| Dart / CocoaPods / OHOS 包名 | `techpie_native_plugin` |
| Dart 导入入口 | `package:techpie_native_plugin/techpie_native_plugin.dart` |
| Swift Package 与产品名称 | `TechPieNativePlugin` |
| Swift 源码导入的底层模块 | `TechPieEcardAuth` |

## 代理配置

- 桌面端（macOS / Linux / Windows）：传入 TechPie 当前对校园域名解析得到的 HTTP 代理指令，格式为 `DIRECT` 或 `PROXY host:port`。
- 移动端（Android / iOS / watchOS / OHOS）：传入 `SYSTEM`。各端行为如下：
  - Android：调用系统 `ProxySelector`
  - OHOS：读取系统 HTTP 代理
  - iOS：通过 CFNetwork 解析系统代理，使用插件内置的 Mbed TLS
  - watchOS：使用 `URLSession` 的系统线路

## 证书校验与日志

- 网络请求严格校验证书链、有效期和域名，内置 Mozilla 2026-11-05 公共根库。
- 公开库日志不记录登录凭据、个人信息及校园响应体。

## 支持构建的平台

当前支持构建以下平台目标：Android、iOS、watchOS、macOS、Linux、Windows、OHOS。

提供构建产物不代表已在所有平台的真实设备上完成验证。

## 发布包内容与校验

产物仓库 `vvbbnn00/techpie-native-plugin-release` 仅包含允许发布的调用接口、预编译二进制、第三方许可和校验清单：

- `SHA256SUMS`：发布文件的 SHA-256 校验值，用来检查文件是否完整
- `licenses/`：第三方依赖的许可证文件
