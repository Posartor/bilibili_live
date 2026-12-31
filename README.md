# Bilibili Live for Home Assistant

一个轻量级的 Home Assistant 自定义集成，用于监控指定 Bilibili 主播的直播间开播状态与详细信息。无需配置 Cookie，无需 WBI 鉴权，直接调用 Bilibili 直播公开状态接口，适合配合仪表盘卡片或自动化实现开播提醒。

## 特性

- **免 Cookie / 免 WBI 鉴权**：使用直播公开接口 `api.live.bilibili.com/room/v1/Room/get_status_info_by_uids`，避免旧版空间接口频繁返回 `412` 风控错误。
- **适配新版 Home Assistant**：兼容 `async_forward_entry_setups` 与 `async_unload_entry`，支持在界面直接重载或卸载集成。
- **开箱即用的 UI 配置**：支持通过界面输入主播 UID 添加多个监控实体，自动校验 UID 格式与重复项，内置中英文翻译。
- **丰富的直播间属性**：实时获取开播状态、标题、主播名、房间号、直播分区、开播时间、头像、封面与关键帧截图。

## 安装

### 方式一：通过 HACS 安装（推荐）

1. 在 Home Assistant 中打开 **HACS → 集成**，点击右上角菜单选择 **自定义存储库**。
2. 仓库地址填入 `https://github.com/Posartor/bilibili_live`，类别选择 **集成（Integration）** 并添加。
3. 搜索并下载 **Bilibili Live**，完成后重启 Home Assistant。

### 方式二：手动安装

1. 前往 [Latest Release](https://github.com/Posartor/bilibili_live/releases/latest) 下载最新版本压缩包。
2. 解压后将 `custom_components/bilibili_live` 目录复制到 Home Assistant 配置目录下的 `custom_components/` 中：
   ```text
   <HA配置目录>/custom_components/bilibili_live
   ```
3. 重启 Home Assistant。

## 配置

1. 打开 Home Assistant **设置 → 设备与服务 → 添加集成**，搜索 **Bilibili Live**。
2. 填入 **主播 UID**（纯数字）与 **自定义名称**，点击提交即可：
   - 若自定义名称保持默认值 `Bilibili Live`，实体名会自动使用主播名称；
   - 若填写了自定义名称，实体名将使用你指定的名称。

## 实体状态与属性

传感器实体状态（`state`）为 `直播中` 或 `休息中`，并附带以下属性：

| 属性名 | 说明 |
| :--- | :--- |
| `status` | 直播状态（`直播中` / `休息中`） |
| `live_status` | 原始状态码（`0` 未开播，`1` 直播中，`2` 轮播中） |
| `title` | 直播间标题 |
| `name` | 主播名称 |
| `room_id` | 直播间房间号 |
| `area` | 当前直播分区 |
| `live_time` | 本场开播时间（开播时显示，未开播为空） |
| `face` | 主播头像链接 |
| `url` | 直播间跳转链接 |
| `cover` | 直播间封面链接（无封面时回退为关键帧截图） |
| `keyframe` | 直播间实时关键帧截图链接 |

## 自动化示例（开播推送）

```yaml
alias: B站主播开播提醒
trigger:
  - platform: state
    entity_id: sensor.your_streamer_entity
    from: "休息中"
    to: "直播中"
action:
  - service: notify.mobile_app_your_phone
    data:
      title: "{{ state_attr('sensor.your_streamer_entity', 'name') }} 开播啦"
      message: "{{ state_attr('sensor.your_streamer_entity', 'title') }}"
      data:
        url: "{{ state_attr('sensor.your_streamer_entity', 'url') }}"
```

## 更新日志

### v3.0.0
- 切换至免 Cookie、免 WBI 鉴权的直播公开状态接口（`get_status_info_by_uids`），彻底解决旧版接口 `412` 风控报错。
- 修复新版 Home Assistant 启动报错：迁移至 `async_forward_entry_setups`，补充 `async_unload_entry` 支持热重载与卸载。
- 新增 `room_id`、`live_status`、`area`、`live_time`、`keyframe` 等实体属性，保持原有属性 100% 向下兼容。
- 增加配置流 UID 校验、英文翻译及 HACS 元数据（`hacs.json`），避免启动时重复拉取接口。

### v2.0.0
- 适配 Bilibili 空间信息接口与 WBI 鉴权。

### v1.0.0
- 初始版本发布。

## License

[MIT](LICENSE)
