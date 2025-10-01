import os
import shutil
from pathlib import Path

def move_images_to_pic(root_folder, pic_folder):
    exts = {'.png', '.jpg', '.jpeg', '.gif', '.bmp'}
    root = Path(root_folder)
    pic = root / pic_folder
    pic.mkdir(parents=True, exist_ok=True)

    for dirpath, _, filenames in os.walk(root):
        dirpath = Path(dirpath)
        # 跳过pic文件夹本身
        if pic in dirpath.parents or dirpath == pic:
            continue
        for filename in filenames:
            ext = Path(filename).suffix.lower()
            if ext in exts:
                src = dirpath / filename
                # 目标文件名：如有重名自动加数字
                dst = pic / filename
                count = 1
                while dst.exists():
                    stem = dst.stem
                    dst = pic / f"{stem}_{count}{ext}"
                    count += 1
                shutil.move(str(src), str(dst))
                print(f"Moved: {src} -> {dst}")

if __name__ == "__main__":
    # 根目录为当前脚本所在目录下的'笔记'
    move_images_to_pic('笔记', 'pic')
    print("所有图片已移动到 笔记/pic 文件夹！")
