<p align="center">
  <img src="docs/assets/img/mark.svg" width="84" alt="RoBoKfc logo">
</p>

<h1 align="center">RoBoKfc</h1>
<p align="center"><b>A bimanual robot takes the Crazy Thursday shift.</b></p>
<p align="center"><a href="https://github.com/DonghFu">Donghao Fu · @DonghFu</a></p>

<p align="center">
  <a href="https://donghfu.github.io/RoBoKfc/?lang=zh">中文主页</a> ·
  <a href="https://donghfu.github.io/RoBoKfc/?lang=en">Project Page</a> ·
  <a href="https://donghfu.github.io/RoBoKfc/?lang=zh#film">观看短片</a> ·
  <a href="https://donghfu.github.io/RoBoKfc/assets/media/robokfc.mp4">MP4 · 1080p</a>
</p>

[![A simulated robot in a KFC cap and apron holds a fryer basket](docs/assets/img/cover.jpg)](https://donghfu.github.io/RoBoKfc/#film)

## 今天谁值班？

一份鸡腿堡套餐，后厨只有一台双臂机器人。它握住炸篮，放下薯条再提篮沥油。换到备餐台，一只夹爪放鸡排，另一只夹爪合上芝麻面包。最后，两只手一起把托盘推到取餐口。

| 下锅 | 沥油 | 合盖 | 出餐 |
| --- | --- | --- | --- |
| ![炸篮入油](docs/assets/media/fry.jpg) | ![提篮沥油](docs/assets/media/drain.jpg) | ![放下顶包](docs/assets/media/burger.jpg) | ![套餐上桌](docs/assets/media/tray.jpg) |

**全片为脚本驱动的三维仿真动画。** 角色、厨房与食物由 Blender 程序化建模。双臂采用解析逆运动学，抓取、接触、气泡和油滴由脚本编排。工位切换使用剪辑，薯条装盒和托盘摆盘在镜头外完成。画面和合成音效均为创作内容，无实机拍摄、模型训练或性能评测。

The film is a scripted 3D simulation with synthetic sound. Its code controls virtual geometry and cameras. It has no connection to physical kitchen equipment.

## 本地打开项目页

仓库已包含完整视频、字幕和交互场景。克隆后在项目根目录运行以下命令，打开 [中文页面](http://127.0.0.1:8000/?lang=zh) 或 [English page](http://127.0.0.1:8000/?lang=en) 即可观看。

```sh
python3 preview.py
```

点按分镜跳转到相应动作。播放器的字幕菜单可选中文或英文。网页会为小屏设备加载较小的 720p 视频，下载按钮始终提供 1080p 原片。在交互场景中可拖动模型或使用方向键旋转，按 Home 恢复视角。浏览器不支持 WebGL 时会显示对应剧照。

## 从源代码生成短片

在项目根目录使用 Python 3.11。下面的命令通过 `uv` 安装带渲染器的 Blender Python 模块。

```sh
uv venv --python 3.11
source .venv/bin/activate
uv pip install -r film/requirements.txt
```

先生成指定镜头的静帧。预览与最终画面使用不同目录。

```sh
python film/render.py --width 960 --samples 5 --out build/preview --at 1 4 7 11 15 16.5 20 23
```

选择一种渲染方式生成完整序列。

| 设备 | 命令 |
| --- | --- |
| CPU | `python film/render.py` |
| Apple Metal | `python film/render.py --device METAL` |
| 单张 NVIDIA 显卡 | `CUDA_VISIBLE_DEVICES=0 python film/render.py --device CUDA` |
| 两张 NVIDIA 显卡 | `bash film/dual_gpu.sh` |

双卡脚本让 GPU 0、1 分别渲染偶数帧和奇数帧。脚本会跳过已经写好的 PNG。更改场景或分辨率后，请加 `--overwrite` 重新生成同一批画面。渲染中断时直接重跑原命令即可。

```sh
python film/export.py
python film/clouds.py
```

`export.py` 合成音效、机位标识和两种分辨率的 MP4，同时生成中英文 WebVTT 字幕及剧照。程序优先使用环境变量 `FFMPEG` 指定的可执行文件，然后查找系统 FFmpeg，最后使用 `imageio-ffmpeg` 自带的版本。导出需要支持 H.264 和 AAC 的编码器。逐帧中间文件位于 `build/`。重新导出会替换 `docs/assets/media/` 下的成片和剧照，`clouds.py` 会更新 `docs/assets/models/` 下的点云。

## 改动分镜

| 文件 | 作用 |
| --- | --- |
| [timeline.py](film/timeline.py) | 镜头起点、相机位置、焦距与对焦位置 |
| [story.py](film/story.py) | 炸篮、汉堡和托盘的运动轨迹与夹爪开合 |
| [robot.py](film/robot.py) | 工服、双目头部、机械臂与逆运动学 |
| [kitchen.py](film/kitchen.py) · [food.py](film/food.py) | 后厨道具、炸篮与食材几何 |
| [sound.py](film/sound.py) | 电机声、油炸声和取餐铃 |
| [clouds.py](film/clouds.py) | 从网格采样点云，供网页旋转查看 |

## 素材

[矢量图标](docs/assets/img/mark.svg) · [透明底 Logo](docs/assets/img/robokfc.png) · [图标制作记录](film/artwork.md)

本项目为独立趣味创作，与肯德基无官方关联。品牌名称与标识用于表现故事场景。页面设计参考 [AffordCraft](https://affordcraft.github.io/)，字体许可随[字体文件](docs/assets/font/)提供。
