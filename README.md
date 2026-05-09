# 😷 智能口罩检测系统

基于YOLOv8深度学习框架的实时口罩佩戴检测系统，提供Web界面和API接口，支持拍照检测和实时视频检测。


注意注意注意了   此项目的数据集我我忘了从哪弄的，忘了是开源还是私有数据，因此无法发布到github。
但是，我保证模型和数据结果没有造假，同时后续还会长期优化这个项目
当然，此项目作为我这个双非大一计算机小白vibe coding的初次实践

## ✨ 功能特性

- 🎯 **高精度检测** - 基于YOLOv8n模型，mAP50达到86.2%
- 📷 **拍照检测** - 实时摄像头拍照进行单张图片检测
- 🎥 **实时检测** - 摄像头实时视频流连续检测
- 🎨 **精美界面** - 现代化渐变UI设计，视觉效果出色
- 📊 **详细统计** - 实时显示各类别检测数量和置信度
- 🚀 **快速响应** - 优化的检测流程，降低延迟

## 🔍 检测类别

系统可识别三种口罩佩戴状态：

| 类别 | 说明 | 标注颜色 |
|------|------|----------|
| **with_mask** | 正确佩戴口罩 | 🟢 绿色 |
| **without_mask** | 未佩戴口罩 | 🔴 红色 |
| **mask_weared_incorrect** | 口罩佩戴不正确 | 🟡 橙色 |

## 🛠️ 技术栈

### 后端
- **Python 3.8+** - 编程语言
- **Flask 3.0** - Web框架
- **YOLOv8** - 目标检测模型
- **OpenCV** - 图像处理
- **PyTorch** - 深度学习框架

### 前端
- **HTML5 + CSS3 + JavaScript** - 原生技术栈
- **Canvas API** - 图像处理
- **MediaDevices API** - 摄像头访问

## 📋 环境要求

- **操作系统**: Windows 10/11,
- **Python**: 3.8 或更高版本
- **显卡**: 支持CUDA的NVIDIA显卡（推荐）或CPU
- **内存**: 至少4GB RAM
- **浏览器**: Chrome, Firefox, Edge最新版本

## 🚀 快速开始

### 1. 安装Python环境

**方式一：使用pip**
```bash
pip install flask flask-cors ultralytics opencv-python numpy Pillow
```

**方式二：使用Anaconda（推荐）**
```bash
# 创建虚拟环境
conda create -n mask_detection python=3.8

# 激活环境
conda activate mask_detection

# 安装依赖
pip install flask flask-cors ultralytics opencv-python numpy Pillow
```

### 2. 启动服务器

```bash
# 进入项目目录
cd MaskDetection

# 运行API服务
python api.py
```

启动成功后会显示：
```
============================================================
口罩检测系统启动成功！
============================================================
访问地址: http://localhost:5000
测试页面: http://localhost:5000/test
============================================================
按 Ctrl+C 停止服务器
============================================================
```

### 3. 访问界面

**方式一：通过浏览器访问（推荐）**
- 打开浏览器访问：http://localhost:5000

**方式二：通过文件管理器打开**
- 在文件管理器中双击打开 `front/templates/index.html`
- 系统会自动检测服务器状态并提示连接

## 📖 使用说明

### 拍照检测
1. 点击"拍照检测"按钮进入拍照模式
2. 允许浏览器访问摄像头
3. 调整摄像头角度，确保面部清晰可见
4. 点击"拍照"按钮捕获当前画面
5. 系统自动进行检测并显示结果

### 实时检测
1. 点击"实时检测"按钮进入视频模式
2. 允许浏览器访问摄像头
3. 点击"开始检测"启动实时检测（约5 FPS）
4. 系统连续检测并实时显示结果
5. 点击"停止检测"退出实时检测模式

### 查看结果
检测结果包含：
- **标注图像** - 在原图上绘制检测框和标签
- **统计信息** - 显示三个类别的检测数量
- **置信度** - 显示每个检测的置信度分数

## 📁 项目结构

```
MaskDetection/
├── README.md                    # 项目说明文档
├── install_requirements.py      # 一键安装脚本
├── api.py                       # Flask后端API服务
├── datasets/                    # 数据集目录
├── front/                       # 前端文件
│   ├── templates/               # HTML模板
│   │   └── index.html          # 主页面
│   └── static/                  # 静态资源
│       ├── style.css           # 样式文件
│       └── main.js             # 交互脚本
└── runs/                        # 训练和检测结果
    └── mask_detection/         # 模型训练结果
        └── weights/            # 模型权重
            └── best.pt         # 最佳模型
```

## 🔧 API接口

### 测试接口
```
GET /api/test
返回服务器状态和配置信息
```

### 图片检测
```
POST /api/detect/image
参数: image (文件)
返回: 检测结果图像和统计信息
```

### 视频帧检测
```
POST /api/detect/video
参数: frame (base64编码的图像)
返回: 检测结果图像和统计信息
```

## ⚠️ 注意事项

1. **首次使用**
   - 浏览器会请求摄像头权限，请点击"允许"
   - 首次加载模型可能需要几秒钟

2. **性能优化**
   - 推荐使用GPU进行检测（需安装CUDA）
   - 实时检测帧率约5 FPS，平衡速度和效果
   - JPEG压缩质量为80%，减小传输数据量

3. **模型路径**
   - 确保模型文件位于：`runs/mask_detection/weights/best.pt`
   - 如果路径不同，请修改 `api.py` 中的 `MODEL_PATH`

4. **端口占用**
   - 默认使用5000端口
   - 如被占用，请修改 `api.py` 最后一行的 `port=5000`

## 🔍 故障排除

### 问题1: 无法访问摄像头
**解决方案**：
- 检查浏览器权限设置，确保允许访问摄像头
- 确保摄像头未被其他应用占用
- 尝试刷新页面或重启浏览器
- 如果使用HTTPS，确保证书配置正确

### 问题2: 检测速度慢
**解决方案**：
- 检查GPU是否正常工作：`nvidia-smi`
- 降低输入图像分辨率
- 调整模型置信度阈值（`conf`参数）
- 使用更小的模型（YOLOv8n）

### 问题3: 模型加载失败
**解决方案**：
- 检查模型文件路径是否正确
- 确保模型文件存在：`runs/mask_detection/weights/best.pt`
- 检查PyTorch和Ultralytics版本是否兼容

### 问题4: 页面样式显示异常
**解决方案**：
- 清除浏览器缓存（Ctrl+Shift+Delete）
- 使用Chrome、Firefox或Edge最新版本
- 确保通过Flask服务器访问（http://localhost:5000）

### 问题5: 实时检测延迟高
**解决方案**：
- 实时检测已优化为5 FPS
- 检查网络连接速度
- 关闭其他占用GPU的程序
- 确保服务器和客户端在同一局域网

## 📊 性能指标

- **模型**: YOLOv8n（最小模型）
- **精度**: mAP50 86.2%, mAP50-95 59.9%
- **模型大小**: 约6MB
- **推理速度**: 
  - GPU (NVIDIA RTX系列): ~15ms/张
  - CPU: ~100ms/张
- **图片检测**: 单次请求约200-300ms
- **实时检测**: 5 FPS（每帧约200ms）
- **内存占用**: 约500MB-1GB

## 📄 许可证

本项目仅供学习和研究使用。

## 👨‍💻 作者

智能口罩检测系统 - 基于YOLOv8深度学习技术

## 🙏 致谢

- [Ultralytics YOLOv8](https://github.com/ultralytics/ultralytics)
- [Flask](https://flask.palletsprojects.com/)
- [OpenCV](https://opencv.org/)
"# MaskDetection" 
