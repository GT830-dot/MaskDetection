"""
口罩检测系统 - Flask后端API
提供图片和视频推理接口
"""
from pathlib import Path

# 获取项目根目录
BASE_DIR = Path(__file__).parent.resolve()

# 导入依赖包
from flask import Flask, request, jsonify, render_template
from flask_cors import CORS
from ultralytics import YOLO
import cv2
import numpy as np
import base64
import io
from PIL import Image

app = Flask(__name__, 
            template_folder=str(BASE_DIR / 'front' / 'templates'),
            static_folder=str(BASE_DIR / 'front' / 'static'))
CORS(app)

# 禁用浏览器缓存
@app.after_request
def add_header(response):
    """添加响应头，禁用缓存"""
    response.headers['Cache-Control'] = 'no-store, no-cache, must-revalidate, post-check=0, pre-check=0, max-age=0'
    response.headers['Pragma'] = 'no-cache'
    response.headers['Expires'] = '-1'
    return response

# 加载模型
MODEL_PATH = BASE_DIR / 'runs' / 'mask_detection' / 'weights' / 'best.pt'
print(f"加载模型: {MODEL_PATH}")
model = YOLO(str(MODEL_PATH))

# 类别名称
CLASS_NAMES = {
    0: 'with_mask',
    1: 'without_mask',
    2: 'mask_weared_incorrect'
}

# 类别颜色 (BGR格式)
CLASS_COLORS = {
    0: (0, 255, 0),      # 绿色 - 戴口罩
    1: (0, 0, 255),      # 红色 - 未戴口罩
    2: (0, 255, 255)     # 黄色 - 戴口罩不正确
}


def draw_results(image, results):
    """在图像上绘制检测结果"""
    for result in results:
        boxes = result.boxes
        if boxes is None:
            continue
        for box in boxes:
            # 获取边界框坐标
            x1, y1, x2, y2 = map(int, box.xyxy[0])
            
            # 获取类别和置信度
            class_id = int(box.cls[0])
            confidence = float(box.conf[0])
            
            # 获取颜色和类别名
            color = CLASS_COLORS.get(class_id, (255, 255, 255))
            class_name = CLASS_NAMES.get(class_id, 'Unknown')
            
            # 绘制边界框
            cv2.rectangle(image, (x1, y1), (x2, y2), color, 2)
            
            # 绘制标签背景
            label = f'{class_name} {confidence:.2f}'
            (label_w, label_h), _ = cv2.getTextSize(label, cv2.FONT_HERSHEY_SIMPLEX, 0.6, 2)
            cv2.rectangle(image, (x1, y1 - label_h - 10), (x1 + label_w, y1), color, -1)
            
            # 绘制标签文本
            cv2.putText(image, label, (x1, y1 - 5), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
    
    return image


@app.route('/')
def index():
    """主页"""
    return render_template('index.html')


@app.route('/api/test')
def api_test():
    """测试API路由"""
    return jsonify({
        'status': 'ok',
        'template_folder': str(app.template_folder),
        'static_folder': str(app.static_folder),
        'model_path': str(MODEL_PATH)
    })


@app.route('/api/detect/image', methods=['POST'])
def detect_image():
    """图片检测接口"""
    try:
        # 获取上传的图片
        if 'image' not in request.files:
            return jsonify({'error': '没有上传图片'}), 400
        
        file = request.files['image']
        
        # 读取图片
        image_bytes = file.read()
        image = Image.open(io.BytesIO(image_bytes))
        image_array = np.array(image)
        
        # 转换RGB到BGR (OpenCV格式)
        if len(image_array.shape) == 3:
            image_bgr = cv2.cvtColor(image_array, cv2.COLOR_RGB2BGR)
        else:
            image_bgr = image_array
        
        # 推理
        results = model(image_bgr, conf=0.25)
        
        # 绘制结果
        result_image = draw_results(image_bgr.copy(), results)
        
        # 转回RGB并用PIL编码（cv2.imencode期望BGR输入，此处必须用PIL）
        result_image_rgb = cv2.cvtColor(result_image, cv2.COLOR_BGR2RGB)
        result_pil = Image.fromarray(result_image_rgb)
        buf = io.BytesIO()
        result_pil.save(buf, format='JPEG', quality=95)
        result_base64 = base64.b64encode(buf.getvalue()).decode('utf-8')
        
        # 统计结果
        detections = []
        for result in results:
            boxes = result.boxes
            if boxes is None:
                continue
            for box in boxes:
                class_id = int(box.cls[0])
                confidence = float(box.conf[0])
                detections.append({
                    'class': CLASS_NAMES.get(class_id, 'Unknown'),
                    'confidence': round(confidence, 3)
                })
        
        return jsonify({
            'success': True,
            'image': f'data:image/jpeg;base64,{result_base64}',
            'detections': detections
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/detect/video', methods=['POST'])
def detect_video():
    """视频帧检测接口"""
    try:
        # 获取base64编码的视频帧
        data = request.json
        if 'frame' not in data:
            return jsonify({'error': '没有视频帧数据'}), 400
        
        # 解码base64图像
        frame_data = data['frame'].split(',')[1] if ',' in data['frame'] else data['frame']
        image_bytes = base64.b64decode(frame_data)
        image = Image.open(io.BytesIO(image_bytes))
        image_array = np.array(image)
        
        # 转换RGB到BGR
        if len(image_array.shape) == 3:
            image_bgr = cv2.cvtColor(image_array, cv2.COLOR_RGB2BGR)
        else:
            image_bgr = image_array
        
        # 推理
        results = model(image_bgr, conf=0.25)
        
        # 绘制结果
        result_image = draw_results(image_bgr.copy(), results)
        
        # 转回RGB并用PIL编码
        result_image_rgb = cv2.cvtColor(result_image, cv2.COLOR_BGR2RGB)
        result_pil = Image.fromarray(result_image_rgb)
        buf = io.BytesIO()
        result_pil.save(buf, format='JPEG', quality=80)
        result_base64 = base64.b64encode(buf.getvalue()).decode('utf-8')
        
        # 统计结果
        detections = []
        for result in results:
            boxes = result.boxes
            if boxes is None:
                continue
            for box in boxes:
                class_id = int(box.cls[0])
                confidence = float(box.conf[0])
                detections.append({
                    'class': CLASS_NAMES.get(class_id, 'Unknown'),
                    'confidence': round(confidence, 3)
                })
        
        return jsonify({
            'success': True,
            'image': f'data:image/jpeg;base64,{result_base64}',
            'detections': detections
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


if __name__ == '__main__':
    print("\n" + "="*60)
    print("口罩检测系统启动成功！")
    print("="*60)
    print(f"访问地址: http://localhost:5000")
    print(f"API测试: http://localhost:5000/api/test")
    print("="*60)
    print("按 Ctrl+C 停止服务器")
    print("="*60 + "\n")
    
    app.run(debug=True, host='0.0.0.0', port=5000, threaded=True)
