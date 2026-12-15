# -*- coding: utf-8 -*-
# v7 学术论文：基于Blender的混凝土重力坝三维建模与程序化场景可视化研究
from pathlib import Path
from docx import Document
from docx.shared import Pt, Cm
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

BASE = Path(r"C:\Users\asus\Doubao\chats\2026-12-15\new-chat\gravity_dam_v7")
SHOTS = BASE / "shots"
RENDERS = BASE / "renders"
OUT = Path(r"C:\Users\asus\Doubao\chats\2026-12-15\new-chat") / "混凝土重力坝Blender三维建模论文_v7.docx"

doc = Document()
sec = doc.sections[0]
sec.page_width = Cm(21.0); sec.page_height = Cm(29.7)
sec.top_margin = Cm(2.5); sec.bottom_margin = Cm(2.5)
sec.left_margin = Cm(2.5); sec.right_margin = Cm(2.5)

def set_font(run, cn='宋体', en='Times New Roman', size=10.5, bold=False):
    run.font.name = en; run.font.size = Pt(size); run.font.bold = bold
    run._element.rPr.rFonts.set(qn('w:eastAsia'), cn)

def body(text, indent=True, sa=4):
    p = doc.add_paragraph()
    pf = p.paragraph_format
    pf.line_spacing = 1.5; pf.space_before = Pt(0); pf.space_after = Pt(sa)
    if indent: pf.first_line_indent = Pt(21)
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    set_font(p.add_run(text), cn='宋体', size=10.5)
    return p

def h1(t):
    p = doc.add_paragraph(); p.paragraph_format.space_before = Pt(12); p.paragraph_format.space_after = Pt(6)
    set_font(p.add_run(t), cn='黑体', size=12, bold=True)

def h2(t):
    p = doc.add_paragraph(); p.paragraph_format.space_before = Pt(6); p.paragraph_format.space_after = Pt(3)
    set_font(p.add_run(t), cn='黑体', size=10.5, bold=True)

def figure(name, caption, width=13.5, folder=SHOTS):
    p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(6); p.paragraph_format.space_after = Pt(1)
    p.add_run().add_picture(str(folder/name), width=Cm(width))
    c = doc.add_paragraph(); c.alignment = WD_ALIGN_PARAGRAPH.CENTER
    c.paragraph_format.space_after = Pt(8)
    set_font(c.add_run(caption), cn='黑体', size=9)

# 题名
t = doc.add_paragraph(); t.alignment = WD_ALIGN_PARAGRAPH.CENTER
t.paragraph_format.space_after = Pt(10)
set_font(t.add_run('基于Blender的混凝土重力坝三维建模与程序化场景可视化研究'), cn='黑体', size=18)

au = doc.add_paragraph(); au.alignment = WD_ALIGN_PARAGRAPH.CENTER
au.paragraph_format.space_after = Pt(2)
set_font(au.add_run('【作者姓名】'), cn='楷体', size=12)
unit = doc.add_paragraph(); unit.alignment = WD_ALIGN_PARAGRAPH.CENTER
unit.paragraph_format.space_after = Pt(10)
set_font(unit.add_run('（华北水利水电大学 水利学院，河南 郑州 450046）'), cn='宋体', size=9)

# 摘要
ab = doc.add_paragraph(); ab.paragraph_format.line_spacing = 1.5; ab.paragraph_format.space_after = Pt(3)
set_font(ab.add_run('摘要：'), cn='黑体', size=9, bold=True)
set_font(ab.add_run(
 '针对传统二维工程图纸难以直观表达重力坝空间形体及其与上下游水流、周边地形关系的问题，本文以一座坝高60 m的'
 '混凝土重力坝为对象，采用开源三维软件Blender，按照“拟定梯形断面—沿坝轴线挤出成体—补充溢流与坝顶防护细部—'
 '多层分形噪声位移生成环抱河谷地形—布置反射水面—内置图元程序化散布针叶树—双层噪声混凝土PBR并接入木纹与草地'
 'PBR贴图—蓝天日出HDRI环境与主补光—三视角Cycles渲染”的技术路线完成三维建模与场景可视化。模型依次建立了坝体主体、'
 '3座溢流闸墩与2扇钢闸门、倾斜溢流堰面、坝顶道路、防浪墙、防护栏杆、木质甲板及消力池护坦；采用5层倍频程分形'
 '噪声（FBM）对规则网格顶点做竖向位移，生成河谷下凹、两侧山体环抱的起伏地形；布置低粗糙度、半透明带透射的'
 '反射水面表达上游水库与下游河道；以“内置圆柱树干＋三层圆锥叠合”的针叶松树程序化生成120棵树木并沿两侧缓坡'
 '随机散布；混凝土采用双层噪声控制颜色斑驳与粗糙度并叠加Bump凹凸，木质甲板接入经GitHub开源仓库下载的'
 'albedo/normal/roughness三件套PBR贴图，地表平铺草地漫反射与法线贴图；配合蓝天日出HDRI环境贴图、暖白平行主光与柔光补光，通过Cycles OPTIX GPU'
 '加速、512采样、OpenImageDenoise降噪输出全景、上游正视、下游俯视三视角成品图。结果表明，所建模型能够清晰'
 '表达竖直上游面、下游斜坡面、溢流结构、坝顶防护体系、上下游水位与环抱山体的空间关系，可为重力坝结构形态的'
 '课堂教学与方案初步表达提供直观支持。'), cn='仿宋', size=9)

kw = doc.add_paragraph(); kw.paragraph_format.line_spacing = 1.5
set_font(kw.add_run('关键词：'), cn='黑体', size=9, bold=True)
set_font(kw.add_run('混凝土重力坝；Blender；三维建模；分形噪声地形；程序化植被；PBR材质；Cycles渲染；可视化'), cn='仿宋', size=9)

# 1 引言
h1('1  引言')
body('重力坝是依靠坝体自重产生的抗滑力维持稳定的挡水建筑物，具有结构简单、施工方便、对地质条件适应性较强'
 '等优点，是水利水电工程中应用最广泛的坝型之一。在传统教学与设计中，重力坝的形体主要依靠平面图、剖面图等'
 '二维图纸表达，初学者需要在头脑中将多张图纸投影拼合为立体形态，难以直接把握上游面、下游斜坡面、溢流闸墩、'
 '坝顶防护结构、上下游水位与周边山体之间的空间关系，教学与方案沟通效率较低。')
body('随着计算机图形学与建筑信息模型技术的发展，三维可视化已成为水工建筑物设计与教学的重要辅助手段。商业BIM'
 '软件功能完整但授权成本较高，而开源软件Blender具备建模、程序化材质、程序化地形、灯光与渲染的完整功能，'
 '且免费可获取，适合在缺乏专业BIM软件的条件下完成建筑形体与周边环境的三维表达。本文以混凝土重力坝为研究'
 '对象，利用Blender完成从设计断面到三维实体的建模，补充溢流、消能与坝顶防护等细部构造，并以分形噪声位移'
 '生成起伏河谷地形、内置图元程序化生成水面与植被，采用双层噪声混凝土PBR材质、接入木纹与草地PBR贴图、蓝天'
 'HDRI环境与主补光，通过Cycles渲染器从三个视角输出成品图，为重力坝结构形态的直观教学提供参考。')

# 2 结构与剖面
h1('2  混凝土重力坝结构与剖面设计')
h2('2.1  工作原理与主要荷载')
body('混凝土重力坝的基本工作原理是依靠坝体自身重量在坝基面上产生的摩擦力与抗剪断力，抵抗上游库水对坝面的'
 '水平推力，使坝体不发生沿基面的滑动或倾覆。作用于坝体的主要荷载包括：坝体自重、上游静水压力（水压力随水深'
 '线性增大）、坝底扬压力、下游静水压力、泥沙压力、浪压力以及地震作用等。为充分利用自重抗滑，重力坝断面'
 '较为宽厚，上游面通常近于竖直，下游面做成斜坡，并在坝顶设置溢流闸墩、闸门、防浪墙与交通道路等细部结构，'
 '在坝趾下游设置消力池以消耗下泄水流能量。')
h2('2.2  剖面尺寸拟定')
body('重力坝的典型剖面为上窄下宽的梯形。设坝高为H，坝顶宽为a，坝底宽为B，下游面坡率m为下游面水平投影与'
 '竖直高度之比。本模型参照中小型重力坝的常用比例取值：坝高H=60 m，坝顶宽a=6 m，坝底宽B=51 m，下游坡率'
 'm=0.75，坝长L=120 m，正常蓄水位取45 m（低于坝顶15 m以保留安全超高），中部设3座溢流闸墩与2扇钢闸门。'
 '上述尺寸用于形体表达，不替代工程设计中的抗滑稳定与应力验算。')

# 3 技术方案
h1('3  Blender建模与渲染技术方案')
h2('3.1  断面拉伸成坝体与细部构造')
body('重力坝是沿坝轴线等断面延伸的长条结构体，因此采用“断面拉伸法”：先在垂直于坝轴线的剖面上绘制梯形设计'
 '断面（上游趾、下游趾、下游坝顶、上游坝顶四点围成），再将该断面沿坝轴线（Y方向）向两侧各延伸60 m、合计'
 '120 m，挤出形成封闭的三维坝体实体。在主坝体基础上按水工构造依次补充细部：中部溢流段布置3座混凝土闸墩，'
 '墩间设2扇钢闸门，两孔之间由坝顶（x≈4 m、z=62 m）向下游（x≈26 m、z=30 m）倾斜的四边形溢流堰面替代'
 '水平平板，使其顺下游坡向跌落；坝顶铺设道路，上游侧修建3.2 m高防浪墙，道路两侧每隔6 m设置金属立柱并连接'
 '双道扶手形成防护栏杆；坝顶临空侧铺设一块木质甲板；坝趾下游修建消力池与护坦板以消能防冲。坝体主体与'
 '溢流、消力细部构造如图1所示。')
figure('02_dam.png', '图1  断面拉伸形成的坝体主体与溢流闸墩、闸门、消力池细部构造')

h2('3.2  分形噪声位移生成环抱河谷地形')
body('为避免规则台阶块体堆砌山体的“沙盘感”，本模型以纯程序化方式生成地形：先在顺河方向（X）与垂直坝轴'
 '方向（Y）上铺设间距2.5 m的规则网格，再对每个网格顶点的竖向坐标Z施加5层倍频程、振幅逐次减半的分形噪声'
 '（FBM，由多层正弦叠加而成）位移；同时令中部河槽下凹至河床高程，坝肩两侧随水平距离线性抬升至约61 m后'
 '向外延伸为山体，在坝体投影区压平至基岩高程并做平滑过渡，形成河谷下凹、两侧山峦环抱的自然起伏形态。该'
 '方法无需外部地形贴图或扫描数据，即可得到连续、有层次的坡地表面，如图2所示。')
figure('04_water.png', '图2  分形噪声位移生成的环抱河谷地形与坝体空间配合')

h2('3.3  上下游反射水面布置')
body('在地形之上分别布置半透明蓝色的反射水面平面：上游侧建立至45 m正常蓄水位的水库水面，下游侧在消力池后'
 '建立浅水河道水面。水面材质采用噪声蓝基色、alpha=0.86、透射系数0.2、粗糙度0.04，以低粗糙度配合环境与'
 '坝体反射表现平静水面，避免使用厚重的实体水体盒。')

h2('3.4  内置图元程序化针叶树散布')
body('植被采用程序化生成：直接调用Blender内置圆柱图元作为树干，在其上方由下而上叠合三层半径递减的内置圆锥'
 '图元，形成下宽上窄的针叶松树轮廓，组合成单棵树木；再按随机种子在两侧坝肩缓坡（|y|∈[38,96]）随机布置'
 '120棵，自动避开坝体与水面区域，经随机缩放形成疏密自然的林带，如图3所示。该方式以少量基础几何体经随机'
 '缩放与散布形成成片植被，避免逐棵手工建模；采用内置图元可保证圆锥冠体具备正确的封顶与法线而稳定显示。')
figure('06_materials.png', '图3  整体赋色布局：坝体、反射水面、程序化松林与环抱地形')

h2('3.5  双层噪声混凝土PBR与木纹、草地贴图接入')
body('模型采用基于物理的渲染（PBR）材质。坝体、闸墩、堰面与防浪墙采用双层噪声混凝土材质：第一层噪声'
 '（Scale=4.5、Detail=5、Roughness=0.75）经色阶映射控制表面0.38→0.80的浅灰到灰白颜色斑驳，并驱动'
 'Bump（强度0.5）产生微弱水泥凹凸；第二层噪声（Scale=20、Detail=2）映射到粗糙度输入，使表面粗糙度在'
 '0.78～0.95间自然变化，基础粗糙度0.85，避免大面积纯白塑料感。坝顶木质甲板接入经镜像代理从GitHub开源仓库'
 '（playtex-ai/creator-playground）下载的CC0木纹PBR三件套：albedo图作为基础色、normal图经'
 'NormalMap（强度0.6）控制凹凸、roughness图控制粗糙度；环抱地形则平铺草地漫反射贴图并叠加草地法线贴图'
 '（NormalMap强度0.55，沿地形坐标22倍重复），取代纯色岩土块；'
 '水面为半透明低粗糙度反射材质；树冠深绿、树干棕褐；闸门与栏杆使用高金属度（0.85）金属材质；坝顶道路'
 '使用深灰色沥青。各材质参数符合物理取值范围。')

h2('3.6  蓝天HDRI环境、布光与三视角Cycles渲染')
body('环境采用经镜像代理从开源three.js示例库下载的户外蓝天日出HDRI（blouberg_sunrise_2_1k.hdr）作为'
 '环境贴图，经ShaderNodeTexEnvironment接入世界背景，提供真实的天空渐变、日照方向与物体间的环境反射'
 '（背景强度0.85），使水面映出蓝天白云、混凝土获得柔和天光漫射；灯光另设主光加补光：在斜上方放置暖白'
 '平行日光（SUN，能量3.5）作为主光并投射软阴影，对侧放置柔光面光源（AREA，能量900、直径80）减弱暗部、'
 '分离主体与背景。渲染选用Cycles渲染器，'
 '启用OPTIX GPU加速，设置512采样并开启OpenImageDenoise降噪，最大反弹12次，色彩管理采用AgX（Medium High'
 'Contrast），输出1920×1080成品图。机位设置三视角：高空斜俯全景、上游迎水面正视、下游背水俯视，分别'
 '展示整体布局、挡水面与水位、背坡与消力池尾水。')

# 4 实现结果
h1('4  建模实现与可视化结果分析')
body('按照上述技术路线，模型完整表达了重力坝的主要组成部分与周边环境：竖直的上游面挡水、倾斜的下游面传力、'
 '中部溢流闸墩与闸门控制泄流、坝顶道路与防浪墙栏杆构成防护体系，坝趾消力池承接下泄水流；分形噪声地形'
 '形成环抱河谷的起伏山坡，半透明反射水面标明上下游水位关系并映出坝体与林木倒影，程序化针叶树沿两侧缓坡'
 '散布。与早期单一棱柱体及台阶块体模型相比，本模型以程序化起伏地形、反射水面与成片植被替代规则堆砌，配合'
 '双层噪声混凝土材质、开源木纹贴图与光线追踪渲染，改善了形体的空间完整度。模型主要几何与构造参数见表1，'
 '三视角Cycles渲染成品如图4～图6所示。')

# 表1 三线表
cap = doc.add_paragraph(); cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
cap.paragraph_format.space_before = Pt(6); cap.paragraph_format.space_after = Pt(2)
set_font(cap.add_run('表1  重力坝模型主要几何与构造参数'), cn='黑体', size=9)

rows = [
    ('参数', '符号', '取值'),
    ('坝高', 'H', '60 m'),
    ('坝顶宽', 'a', '6 m'),
    ('坝底宽', 'B', '51 m'),
    ('下游坡率（水平∶竖直）', 'm', '0.75'),
    ('坝长', 'L', '120 m'),
    ('溢流闸墩', '—', '3座'),
    ('钢闸门', '—', '2扇'),
    ('防浪墙高', '—', '3.2 m'),
    ('正常蓄水位', '—', '45 m（超高15 m）'),
    ('地形网格间距', '—', '2.5 m'),
    ('地形分形噪声倍频程', '—', '5层'),
    ('程序化植被', '—', '内置图元三层圆锥针叶树120棵，缓坡随机散布'),
    ('渲染采样/分辨率', '—', '512采样，1920×1080，Cycles OPTIX'),
]
table = doc.add_table(rows=len(rows), cols=3)
table.alignment = WD_TABLE_ALIGNMENT.CENTER
for i, row in enumerate(rows):
    for j, val in enumerate(row):
        cell = table.cell(i, j); cell.text = ''
        cp = cell.paragraphs[0]; cp.alignment = WD_ALIGN_PARAGRAPH.CENTER
        set_font(cp.add_run(val), cn=('黑体' if i == 0 else '宋体'), size=9, bold=(i == 0))

def set_border(cell, edge, sz, val='single'):
    tcPr = cell._tc.get_or_add_tcPr()
    b = tcPr.find(qn('w:tcBorders'))
    if b is None:
        b = OxmlElement('w:tcBorders'); tcPr.append(b)
    el = OxmlElement(f'w:{edge}')
    el.set(qn('w:val'), val); el.set(qn('w:sz'), str(sz))
    el.set(qn('w:space'), '0'); el.set(qn('w:color'), '000000')
    b.append(el)

n = len(rows)
for j in range(3):
    set_border(table.cell(0, j), 'top', 12)
    set_border(table.cell(0, j), 'bottom', 6)
    set_border(table.cell(n-1, j), 'bottom', 12)
    for i in range(1, n):
        set_border(table.cell(i, j), 'left', 0, 'none')
        set_border(table.cell(i, j), 'right', 0, 'none')

figure('gravity_dam_v7_wide.png', '图4  高空斜俯全景：坝体、上游水库、背水坡与环抱山体', folder=RENDERS)
figure('gravity_dam_v7_upstream.png', '图5  上游迎水面正视：竖直挡水面、闸墩闸门与水库倒影', folder=RENDERS)
figure('gravity_dam_v7_down.png', '图6  下游背水俯视：背水斜坡、消力池尾水与两岸松林', folder=RENDERS)

# 5 结论
h1('5  结论')
body('本文利用开源软件Blender完成了一座坝高60 m混凝土重力坝的三维建模与程序化场景可视化，采用断面拉伸法'
 '得到坝体实体，补充了溢流闸墩、钢闸门、倾斜溢流堰、消力池护坦、坝顶道路、防浪墙、栏杆与木质甲板等细部'
 '构造；以5层倍频程分形噪声位移生成环抱河谷地形，以半透明反射平面布置上下游水面，以“内置圆柱树干＋三层'
 '圆锥”程序化生成120棵散布的针叶树；采用双层噪声混凝土PBR材质，接入木纹与草地PBR贴图、蓝天日出HDRI'
 '环境与主补光布光，并经Cycles OPTIX GPU降噪渲染，输出全景、上游正视、下游俯视三视角成品图。'
 '整套建模脚本、渲染图与论文已整理为开源工程仓库便于复用。成果能够直观呈现重力坝及其与水流、山体、植被的'
 '空间关系，可用于课堂演示和方案初步表达。')
body('受篇幅、软件定位与程序化几何限制，本模型为形体示意，针叶树与山体几何较为简化，未包含坝内廊道、启闭'
 '设备、详细消能工与钢筋构造，也未进行抗滑稳定与应力计算；混凝土主体仍采用程序化噪声而非真实扫描贴图，'
 '植被为低模几何、未使用扫描地形。后续可引入真实混凝土PBR贴图、高精度植被模型与扫描地形，补充细部构造，'
 '并结合水力学与结构力学方法开展稳定和应力分析，使模型由可视化表达走向辅助设计分析。')

# 参考文献
h1('参考文献')
refs = [
    '[1] 林继镛. 水工建筑物[M]. 5版. 北京: 中国水利水电出版社, 2009.',
    '[2] 潘家铮. 重力坝设计[M]. 北京: 水利电力出版社, 1987.',
    '[3] 张光斗, 王光纶. 水工建筑物[M]. 北京: 中国水利水电出版社, 1994.',
    '[4] Blender Foundation. Blender 5.3 Documentation[EB/OL]. [2026-12-15]. https://docs.blender.org/.',
    '[5] playtex-ai. Creator Playground: CC0 PBR Material Assets[EB/OL]. [2026-12-15]. https://github.com/playtex-ai/creator-playground.',
    '[6] mrdoob. three.js Examples Textures: Grass Albedo/Normal and Blouberg Sunrise HDRI[EB/OL]. [2026-12-15]. https://github.com/mrdoob/three.js/tree/r160/examples/textures.',
]
for ref in refs:
    p = doc.add_paragraph()
    p.paragraph_format.line_spacing = 1.5
    p.paragraph_format.left_indent = Pt(21); p.paragraph_format.first_line_indent = Pt(-21)
    set_font(p.add_run(ref), cn='宋体', size=9)

doc.save(str(OUT))
print('PAPER_SAVED', OUT)
