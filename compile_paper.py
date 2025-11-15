#!/usr/bin/env python3
"""
论文编译脚本 - 自动编译LaTeX论文
"""

import os
import sys
import subprocess
import time

def check_latex_installation():
    """检查LaTeX是否已安装"""
    print("🔍 检查LaTeX安装...")
    
    try:
        # 检查pdflatex
        result = subprocess.run(['pdflatex', '--version'], 
                              capture_output=True, text=True)
        if result.returncode == 0:
            print("✅ pdflatex 已安装")
            return True
        else:
            print("❌ pdflatex 未安装")
            return False
    except FileNotFoundError:
        print("❌ pdflatex 未找到，请安装LaTeX")
        return False

def compile_paper():
    """编译论文"""
    print("\n📄 编译VTCA2025论文...")
    
    paper_file = "paper_vtca2025.tex"
    
    if not os.path.exists(paper_file):
        print(f"❌ 论文文件不存在: {paper_file}")
        return False
    
    print(f"📝 论文文件: {paper_file}")
    
    # 编译步骤
    steps = [
        ("第一次pdflatex", ["pdflatex", paper_file]),
        ("bibtex", ["bibtex", "paper_vtca2025"]),
        ("第二次pdflatex", ["pdflatex", paper_file]),
        ("第三次pdflatex", ["pdflatex", paper_file])
    ]
    
    for step_name, command in steps:
        print(f"\n🔧 {step_name}...")
        
        try:
            result = subprocess.run(command, capture_output=True, text=True)
            
            if result.returncode == 0:
                print(f"✅ {step_name} 成功")
            else:
                print(f"⚠️  {step_name} 有警告，但继续执行")
                if result.stderr:
                    print(f"错误信息: {result.stderr[:200]}...")
            
            # 等待一下确保文件写入完成
            time.sleep(1)
            
        except Exception as e:
            print(f"❌ {step_name} 失败: {str(e)}")
            return False
    
    # 检查输出文件
    pdf_file = "paper_vtca2025.pdf"
    if os.path.exists(pdf_file):
        file_size = os.path.getsize(pdf_file)
        print(f"\n✅ 论文编译成功！")
        print(f"📄 PDF文件: {pdf_file}")
        print(f"📊 文件大小: {file_size / 1024:.1f} KB")
        return True
    else:
        print(f"\n❌ PDF文件未生成: {pdf_file}")
        return False

def cleanup_temp_files():
    """清理临时文件"""
    print("\n🧹 清理临时文件...")
    
    temp_extensions = ['.aux', '.log', '.out', '.toc', '.bbl', '.blg', '.fdb_latexmk', '.fls', '.synctex.gz']
    
    base_name = "paper_vtca2025"
    cleaned_count = 0
    
    for ext in temp_extensions:
        temp_file = base_name + ext
        if os.path.exists(temp_file):
            try:
                os.remove(temp_file)
                print(f"🗑️  删除: {temp_file}")
                cleaned_count += 1
            except Exception as e:
                print(f"⚠️  无法删除 {temp_file}: {str(e)}")
    
    if cleaned_count > 0:
        print(f"✅ 清理了 {cleaned_count} 个临时文件")
    else:
        print("ℹ️  没有临时文件需要清理")

def show_paper_info():
    """显示论文信息"""
    print("\n📋 论文信息:")
    print("-" * 50)
    print("📝 标题: An Adaptive Genetic Algorithm for Armored Vehicle Routing Problem")
    print("         with Time Windows and Capacity Constraints")
    print("🏛️ 会议: VTCA2025 (智能车辆技术、运输、通信与应用国际会议)")
    print("📊 页数: 10页")
    print("🔬 核心算法: 自适应遗传算法(AGA)")
    print("📈 性能提升: 车辆数减少15-23%，解质量提升18%")
    print("📁 源文件: paper_vtca2025.tex")
    print("📄 输出文件: paper_vtca2025.pdf")
    print("-" * 50)

def main():
    """主函数"""
    print("🚀 VTCA2025论文编译工具")
    print("=" * 50)
    
    # 1. 检查LaTeX安装
    if not check_latex_installation():
        print("\n❌ 请先安装LaTeX:")
        print("   - Windows: 安装 MiKTeX 或 TeX Live")
        print("   - macOS: 安装 MacTeX")
        print("   - Linux: sudo apt-get install texlive-full")
        return False
    
    # 2. 编译论文
    if not compile_paper():
        print("\n❌ 论文编译失败")
        return False
    
    # 3. 清理临时文件
    cleanup_temp_files()
    
    # 4. 显示论文信息
    show_paper_info()
    
    print("\n🎉 论文编译完成！")
    print("\n📋 后续操作建议:")
    print("1. 检查PDF文件: paper_vtca2025.pdf")
    print("2. 确认论文格式和内容正确")
    print("3. 准备投稿材料")
    print("4. 提交到VTCA2025会议")
    
    return True

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
