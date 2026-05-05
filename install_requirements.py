"""
一键安装推理环境脚本
自动安装口罩检测系统运行所需的所有依赖包
"""
import subprocess
import sys
import os


def check_python_version():
    """检查Python版本是否满足要求"""
    print("=" * 60)
    print("检查Python版本...")
    print("=" * 60)
    
    version = sys.version_info
    print(f"当前Python版本: {version.major}.{version.minor}.{version.micro}")
    
    if version.major < 3 or (version.major == 3 and version.minor < 8):
        print("\n❌ 错误: Python版本过低!")
        print("请使用Python 3.8或更高版本")
        sys.exit(1)
    
    print("✅ Python版本符合要求\n")


def install_packages():
    """安装推理所需的依赖包"""
    packages = [
        "flask==3.0.0",
        "flask-cors==4.0.0",
        "ultralytics==8.0.196",
        "opencv-python==4.8.1.78",
        "numpy==1.24.3",
        "Pillow==10.1.0"
    ]
    
    print("=" * 60)
    print("开始安装依赖包...")
    print("=" * 60)
    
    for i, package in enumerate(packages, 1):
        print(f"\n[{i}/{len(packages)}] 正在安装 {package}...")
        try:
            subprocess.check_call(
                [sys.executable, "-m", "pip", "install", package],
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL
            )
            print(f"✅ {package} 安装成功")
        except subprocess.CalledProcessError as e:
            print(f"❌ {package} 安装失败: {e}")
            return False
    
    return True


def verify_installation():
    """验证安装是否成功"""
    print("\n" + "=" * 60)
    print("验证安装...")
    print("=" * 60)
    
    required_modules = {
        'flask': 'Flask',
        'flask_cors': 'flask-cors',
        'ultralytics': 'ultralytics',
        'cv2': 'opencv-python',
        'numpy': 'numpy',
        'PIL': 'Pillow'
    }
    
    failed = []
    for module, package in required_modules.items():
        try:
            __import__(module)
            print(f"✅ {package} - 已安装")
        except ImportError:
            print(f"❌ {package} - 未安装")
            failed.append(package)
    
    if failed:
        print(f"\n❌ 以下包安装失败: {', '.join(failed)}")
        return False
    
    return True


def main():
    """主函数"""
    print("\n" + "=" * 60)
    print("😷 口罩检测系统 - 推理环境安装脚本")
    print("=" * 60 + "\n")
    
    # 检查Python版本
    check_python_version()
    
    # 安装依赖包
    if not install_packages():
        print("\n❌ 安装过程中出现错误，请检查网络连接或手动安装")
        sys.exit(1)
    
    # 验证安装
    if not verify_installation():
        print("\n❌ 部分依赖包安装失败，请重新运行此脚本")
        sys.exit(1)
    
    # 安装成功
    print("\n" + "=" * 60)
    print("✅ 所有依赖包安装成功！")
    print("=" * 60)
    print("\n📝 后续步骤：")
    print("  1. 运行服务器: python api.py")
    print("  2. 打开浏览器访问: http://localhost:5000")
    print("\n" + "=" * 60 + "\n")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n⚠️  安装已取消")
        sys.exit(0)
    except Exception as e:
        print(f"\n\n❌ 安装过程中出现错误: {e}")
        sys.exit(1)
