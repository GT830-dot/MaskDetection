"""
YOLOv8 口罩检测模型训练脚本
使用YOLOv8n（最小模型）进行训练
针对类别不平衡优化数据增强策略
"""
from ultralytics import YOLO
import torch
from pathlib import Path
import numpy as np


def get_class_weights(data_yaml_path):
    """根据类别分布计算类别权重"""
    from pathlib import Path
    from collections import Counter
    
    # 读取训练集标签统计类别分布
    data_yaml_path = Path(data_yaml_path)
    train_labels_dir = data_yaml_path.parent / 'train'
    
    class_counts = Counter()
    for label_file in train_labels_dir.glob('*.txt'):
        with open(label_file, 'r') as f:
            for line in f:
                parts = line.strip().split()
                if parts:
                    class_id = int(parts[0])
                    class_counts[class_id] += 1
    
    # 计算类别权重（inverse frequency）
    total = sum(class_counts.values())
    num_classes = len(class_counts)
    
    weights = []
    for i in range(num_classes):
        weight = total / (num_classes * class_counts[i])
        weights.append(weight)
    
    print(f"\n类别分布: {dict(class_counts)}")
    print(f"类别权重: {weights}")
    
    return weights


def main():
    # 项目根目录
    project_root = Path(__file__).parent
    
    # 数据集配置文件
    data_yaml = project_root / "datasets" / "data.yaml"
    
    # 计算类别权重
    class_weights = get_class_weights(data_yaml)
    
    # 预训练模型路径（YOLOv8n是最小模型）
    pretrained_model = "yolov8n.pt"
    
    # 输出目录
    output_dir = project_root / "runs" / "train"
    
    print("="*60)
    print("YOLOv8 口罩检测模型训练")
    print("="*60)
    print(f"数据集配置: {data_yaml}")
    print(f"预训练模型: {pretrained_model}")
    print(f"输出目录: {output_dir}")
    print(f"设备: {'cuda' if torch.cuda.is_available() else 'cpu'}")
    print(f"类别权重: {class_weights}")
    print("="*60)
    
    # 加载预训练模型
    model = YOLO(pretrained_model)
    
    # 开始训练（针对小样本优化）
    results = model.train(
        data=str(data_yaml),
        epochs=100,             # 训练轮数（增加以获得更好的训练效果）
        imgsz=640,               # 输入图像大小
        batch=4,                 # 批次大小（降低以减少内存占用）
        name="mask_detection",   # 实验名称
        project=str(output_dir.parent),
        device='cuda' if torch.cuda.is_available() else 'cpu',
        
        # 类别平衡策略
        # 注意：YOLOv8不支持直接的class_weight参数，需要通过其他方式
        
        # 优化参数
        patience=20,             # 早停耐心值（减少，更快停止）
        save=True,               # 保存检查点
        save_period=5,           # 每5轮保存一次（减少保存频率）
        workers=2,               # 数据加载线程数（减少内存占用）
        
        # 强化的数据增强（针对小样本，平衡增强强度和内存占用）
        hsv_h=0.02,             # 增强色调变化
        hsv_s=0.7,              # 饱和度增强
        hsv_v=0.4,              # 明度增强
        degrees=10.0,           # 旋转角度（降低强度）
        translate=0.1,          # 平移范围
        scale=0.7,              # 缩放范围（降低强度）
        shear=2.0,              # 剪切变换（降低强度）
        perspective=0.0,        # 透视变换（禁用以节省内存）
        flipud=0.0,             # 上下翻转（禁用以节省内存）
        fliplr=0.5,             # 左右翻转概率
        mosaic=1.0,             # 马赛克增强概率（保留，对小目标有效）
        mixup=0.1,              # 混合增强（降低强度以减少内存）
        copy_paste=0.1,         # 复制粘贴增强（降低强度以减少内存）
        
        # 其他参数
        verbose=True,           # 详细输出
        exist_ok=True,          # 覆盖已存在的实验
    )
    
    print("\n" + "="*60)
    print("训练完成！")
    print("="*60)
    print(f"最佳模型: {output_dir.parent / 'mask_detection' / 'weights' / 'best.pt'}")
    print(f"最后模型: {output_dir.parent / 'mask_detection' / 'weights' / 'last.pt'}")
    print("="*60)
    
    return results


if __name__ == "__main__":
    main()
