# ComfyUI-Lingtu-Nodes

安装到 ComfyUI 的 custom_nodes/ComfyUI-Lingtu-Nodes 后重启，即可导入现有灵图工作流 JSON。

| 节点 | 类型 ID | 选择 none 时 |
| --- | --- | --- |
| 灵图·可选加载图片 | RHOptionalLoadImage | IMAGE 和 MASK 均为空 |
| 灵图·可选加载视频 | RHOptionalLoadVideo | 六个输出端口均为空 |
| 灵图·可选加载音频 | RHOptionalLoadAudio | AUDIO 为空 |

节点复用 ComfyUI 的原生文件加载器，视频和音频需要提供 comfy_api.latest 及相应原生节点的 ComfyUI 版本。将工作流用到的素材放入本机 input 目录即可按需选择。连接到空输出的下游节点须支持空值。

与 ComfyUI-Portal 配套使用时，请安装已迁出上述三个节点的 Portal 版本，确保每个节点 ID 只注册一次。
