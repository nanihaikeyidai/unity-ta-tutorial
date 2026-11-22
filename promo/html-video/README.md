## 从 HTML 导出卡通讲解视频

在仓库根目录运行以下 PowerShell 命令。需要 Windows、Python 3.10+、带 libx264 编码器的 FFmpeg，以及 Windows「Microsoft Huihui Desktop」中文语音。导出过程在本机完成。

```powershell
python -m pip install -r promo/html-video/requirements.txt
python promo/html-video/render.py shader.html promo/html-video/presenter.png shader.mp4
```

三个位置参数依次是 UTF-8 HTML、正面卡通人物图和输出 MP4。成片为 1280×720、30 fps，含 AAC 旁白。同名 MP4 在成功导出后替换。可以直接观看 [Shader 课程样片](shader-demo.mp4)。

**画面与配音**　导出器按标题和正文重排成课件。含 `data-speech` 的文档使用这些属性作为完整讲稿，其他文档按主内容区的标题和正文生成旁白。图表、样式和交互演示不会作为屏幕录像保留。长段落会分页，每一页用其独立配音的实际时长控制切换。

**换人物**　推荐正面闭嘴、背景透明的 PNG。自定义人物默认嘴位在可见图像宽度的 50%、高度的 30%。用 `--mouth X Y WIDTH` 校准嘴巴中心和宽度，坐标以裁掉全透明边缘后的左上角为原点，三个数分别是宽、高、宽的比例。例如：

```powershell
python promo/html-video/render.py lesson.html teacher.png lesson.mp4 --mouth 0.52 0.27 0.06
```

**动作**　呼吸、身体重心和头部运动共用贯穿全片的时钟，脚底固定。声音带动下颌开合，强调动作缓入缓出，换页时沿用当前姿势。内置持杖人物另有针对该图配置的手臂形变。其他人物沿用通用身体运动。整张人物图可以直接使用，手臂与躯干有遮挡的复杂手势需要分层素材。

**其他声音和字体**　用 `--voice "Microsoft Zira Desktop"` 可选已安装的英文语音。用 `--font "C:/Windows/Fonts/msyh.ttc"` 指定覆盖文档语言的字体。

