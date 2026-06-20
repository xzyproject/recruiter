from __future__ import annotations

from pathlib import Path

from docx import Document
from fpdf import FPDF


RESUMES: list[dict[str, str]] = [
    {
        "name": "resume_01",
        "text": """姓名：陈宇航
手机号：13800138001
邮箱：chenyuhang01@example.com

教育背景：
2016.09 - 2019.06 清华大学 软件工程 硕士
2012.09 - 2016.06 华中科技大学 计算机科学与技术 本科

工作经历：
2019.07 - 2022.03 北京快购科技有限公司 高级Python开发工程师
负责电商交易、库存、订单中心等核心微服务开发，使用 Python、FastAPI、MySQL、Redis、Kafka 完成高并发服务设计。
主导订单拆单与库存预占链路重构，系统峰值QPS提升40%，故障率下降35%。

2022.04 - 至今 上海星云电商科技有限公司 Python技术负责人
负责电商履约平台微服务架构升级，带领6人研发团队推进服务治理、CI/CD与监控体系建设。
推动 LangChain + OpenAI 在客服质检和商品标签生成中的落地，显著降低人工审核成本。

项目经验：
项目一：电商订单中心微服务平台
基于 FastAPI + Kafka + MySQL + Redis 构建订单、支付、库存、物流四大服务，支持双十一千万级订单流转。
负责服务拆分、数据库分库分表设计、链路追踪和灰度发布。

项目二：智能商品推荐与标签生成系统
结合 Python、Airflow、OpenAI API 与向量检索实现商品标签自动生成，日均处理30万条商品数据。
负责模型调用封装、成本控制策略和审核回流机制。

技能列表：
Python、FastAPI、Django、MySQL、Redis、Kafka、Docker、Kubernetes、微服务、CI/CD、OpenAI API、LangChain

自我评价：
具备5年以上Python后端与微服务经验，熟悉电商场景的高并发系统设计。技术视野完整，既能独立编码，也能推进团队交付与架构演进。""",
    },
    {
        "name": "resume_02",
        "text": """姓名：李沐晨
手机号：13800138002
邮箱：limuchen02@example.com

教育背景：
2018.09 - 2022.06 浙江大学 计算机科学与技术 本科

工作经历：
2022.07 - 2023.08 杭州青禾科技有限公司 Python开发工程师
参与内部数据平台与招聘自动化工具开发，负责 Python 服务接口、数据清洗与定时任务编排。
独立完成岗位画像分析模块，帮助HR缩短筛选时间。

2023.09 - 至今 杭州灵感实验室 AI应用工程师
负责 AI Agent 原型开发，使用 Python、Streamlit、LangChain、OpenAI API 快速搭建演示系统。
参与多个开源项目 issue 修复与文档维护，持续输出技术博客。

项目经验：
项目一：开源简历解析工具贡献者
为社区项目贡献 PDF 解析容错逻辑和手机号提取规则，合并3个PR，累计获得150+ stars 项目维护者认可。

项目二：校园招聘自动化助手
基于 Streamlit + SQLite + Python 构建校招候选人管理工具，支持 JD 匹配和邮件模板生成。
负责产品设计、后端逻辑和部署脚本。

技能列表：
Python、Streamlit、LangChain、SQLite、Pandas、Git、OpenAI API、自动化脚本、Linux

自我评价：
虽然工作年限不长，但学习能力强、动手快，对 AI 应用和开源协作有持续投入。适合培养为高潜工程师。""",
    },
    {
        "name": "resume_03",
        "text": """姓名：王振峰
手机号：13800138003
邮箱：wangzhenfeng03@example.com

教育背景：
2010.09 - 2014.06 北京邮电大学 软件工程 本科

工作经历：
2014.07 - 2018.12 华夏金融信息服务有限公司 Java开发工程师
负责核心账户、支付清结算、风控规则引擎开发，主要技术栈为 Java、Spring、Oracle、MQ。
参与多个总行级项目交付，强调稳定性、合规性和高可用。

2019.01 - 至今 国信科技服务有限公司 架构师
负责传统金融业务系统微服务改造，使用 Spring Boot、Spring Cloud、Nacos、Gateway 完成服务治理。
带队推进配置中心、监控告警、日志平台建设，服务稳定性达到99.99%。

项目经验：
项目一：清结算核心平台改造
将单体清结算系统拆分为多个 Spring Cloud 服务，优化批处理流程，缩短夜间结算窗口40%。

项目二：金融风控规则引擎
实现可配置规则链和审批流，服务上百家分支机构，支持实时告警与审计追踪。

技能列表：
Java、Spring Boot、Spring Cloud、Oracle、Redis、RabbitMQ、Nacos、Docker、分布式系统、金融系统

自我评价：
具备8年以上Java后端经验，擅长稳定性要求高的企业级系统建设。业务理解扎实，但主要集中在传统金融领域。""",
    },
    {
        "name": "resume_04",
        "text": """姓名：周奕辰
手机号：13800138004
邮箱：zhouyichen04@example.com

教育背景：
2016.09 - 2020.06 上海交通大学 计算机科学与技术 本科

工作经历：
2020.07 - 2022.01 深圳跃迁网络科技有限公司 Go后端工程师
负责广告投放平台和实时日志处理服务开发，使用 Go、Kafka、ClickHouse 完成高吞吐数据处理。

2022.02 - 至今 深圳星流云计算有限公司 云原生工程师
聚焦 Go 微服务与 Kubernetes 平台开发，负责服务编排、发布平台和集群可观测性建设。
推动多租户服务治理和弹性伸缩策略上线。

项目经验：
项目一：K8s 应用发布平台
使用 Go + Gin + Kubernetes API 开发内部发布平台，支持灰度发布、回滚和权限控制。

项目二：实时数据处理链路
负责日志采集、消费和清洗链路，优化 Kafka 消费与 Go 协程调度，吞吐提升50%。

技能列表：
Go、Gin、Kubernetes、Docker、Kafka、ClickHouse、Prometheus、云原生、Linux、微服务

自我评价：
技术成长速度快，云原生基础扎实，适合互联网后端与平台方向。Python 不是主栈，但具备良好的工程能力。""",
    },
    {
        "name": "resume_05",
        "text": """姓名：赵欣怡
手机号：13800138005
邮箱：zhaoxinyi05@example.com

教育背景：
2015.09 - 2019.06 南京理工大学 信息管理与信息系统 本科

工作经历：
2019.07 - 2021.05 苏州启航软件有限公司 测试工程师
负责 Web 系统功能测试、接口测试与自动化测试脚本编写，使用 Python + Selenium 建立回归测试流程。

2021.06 - 至今 南京微澜智能科技有限公司 Python开发工程师
从测试转岗开发，负责内部自动化平台、数据处理脚本和招聘运营工具开发。
与业务团队协作紧密，能快速理解流程并落地需求。

项目经验：
项目一：测试自动化平台升级
使用 Python、Pytest、Allure 完成自动化测试平台重构，回归测试时间缩短60%。

项目二：招聘流程自动化系统
基于 Flask + SQLite 开发面试安排和候选人标签工具，打通表单、邮件与状态流转。

技能列表：
Python、Flask、Pytest、Selenium、SQLite、Pandas、自动化测试、接口测试、Linux

自我评价：
从测试转开发后积累了较强的业务理解与交付意识，虽然后端架构经验有限，但适应性强、执行力好。""",
    },
    {
        "name": "resume_06",
        "text": """姓名：黄志鹏
手机号：13800138006
邮箱：huangzhipeng06@example.com

教育背景：
2012.09 - 2015.06 深圳职业技术学院 软件技术 大专

工作经历：
2015.07 - 2019.12 广州速联科技有限公司 Python开发工程师
负责电商ERP系统、订单抓取服务和库存同步任务开发，熟悉 Python、MySQL、Redis、Celery。

2020.01 - 至今 广州拓界网络有限公司 高级后端工程师
主导中台服务拆分与任务调度平台建设，负责接口设计、性能优化和运维协同。
技术产出稳定，能够独立承担复杂模块开发。

项目经验：
项目一：跨境电商订单同步平台
基于 Python + Celery + Redis 实现多平台订单同步，日均处理订单20万+。

项目二：任务调度与告警平台
开发统一任务调度中心，支持失败重试、告警通知和日志检索，提升运维效率。

技能列表：
Python、Flask、Celery、MySQL、Redis、Docker、Linux、接口开发、性能优化

自我评价：
5年以上一线开发经验，动手能力强，解决问题直接有效。学历为大专，但技术实战扎实，适合执行型团队。""",
    },
    {
        "name": "resume_07",
        "text": """姓名：孙浩然
手机号：13800138007
邮箱：sunhaoran07@example.com

教育背景：
2020.09 - 2024.06 华东师范大学 软件工程 本科

工作经历：
2024.07 - 至今 上海新芽信息技术有限公司 Python开发工程师
负责内部后台管理系统和数据导入脚本开发，主要处理简单 CRUD 接口与 Excel 数据处理。

项目经验：
项目一：员工信息管理系统
使用 Django 开发基础后台功能，包括用户管理、角色权限和报表导出。

项目二：销售数据清洗脚本
使用 Python + Pandas 完成 Excel 数据清洗和格式转换，提高运营录入效率。

技能列表：
Python、Django、Pandas、MySQL、Git、Excel

自我评价：
工作经验较短，当前主要负责基础业务开发，期望在正式团队中快速成长并补足工程能力。""",
    },
    {
        "name": "resume_08",
        "text": """姓名：郭俊凯
手机号：13800138008
邮箱：guojunkai08@example.com

教育背景：
2013.09 - 2017.06 四川大学 软件工程 本科

工作经历：
2017.07 - 2020.10 成都幻域互动科技有限公司 C++后端工程师
负责 MMO 游戏服务端开发，主要工作包括战斗逻辑、房间匹配、网络通信和性能调优。

2020.11 - 至今 成都星河游戏科技有限公司 高级C++开发工程师
负责游戏后端框架维护、实时对战服务、延迟优化和跨服架构设计。
长期聚焦高性能 C++ 服务开发。

项目经验：
项目一：实时对战游戏后端
使用 C++、Lua、TCP/UDP 自研服务框架实现实时对战，重点优化延迟和资源消耗。

项目二：跨服匹配系统
设计跨服匹配与排行榜系统，支持百万级玩家在线活动。

技能列表：
C++、Lua、Linux、网络编程、游戏后端、性能优化、Redis、MySQL

自我评价：
具备扎实的 C++ 和高性能服务开发能力，但职业路径主要集中在游戏后端，缺少电商微服务与 Python 体系经验。""",
    },
    {
        "name": "resume_09",
        "text": """姓名：林思睿
手机号：13800138009
邮箱：linsirui09@example.com

教育背景：
2014.09 - 2018.06 同济大学 数字媒体技术 本科

工作经历：
2018.07 - 2021.03 上海见微科技有限公司 前端工程师
负责 React 管理后台、数据可视化和中后台组件库建设，推动前端工程化落地。

2021.04 - 至今 上海序章互动科技有限公司 全栈工程师
使用 React、Node.js、TypeScript 负责业务平台开发，也会用 Python 编写少量自动化脚本和数据接口。
更擅长前端架构与交互体验优化。

项目经验：
项目一：运营中台平台
基于 React + Node.js 构建活动配置与数据分析平台，支持多角色协同和配置下发。

项目二：自动化报表脚本
使用 Python 编写日报生成与数据同步脚本，但未深入参与后端服务架构设计。

技能列表：
React、TypeScript、Node.js、Python、Next.js、ECharts、MySQL、前端工程化

自我评价：
偏全栈但核心优势在前端与产品协作，Python 使用经验存在，但不属于主要竞争力。""",
    },
    {
        "name": "resume_10",
        "text": """姓名：Emily Zhang
手机号：13800138010
邮箱：emily.zhang10@example.com

教育背景：
2015.09 - 2019.06 University of Melbourne Computer Science Bachelor

工作经历：
2019.07 - 2021.08 Sydney Retail Cloud Pty Ltd Python Backend Engineer
Built Python services for retail inventory synchronization and order routing.
Worked with Flask, PostgreSQL, AWS SQS and Docker in a cloud-native environment.

2021.09 - 至今 Singapore Nova AI Labs Senior Python Engineer
Designing AI workflow services and internal productivity tools for recruiting and operations teams.
Collaborate with cross-functional global teams and communicate fluently in English.
Also maintained Redis caching for workflow orchestration and API performance.

项目经验：
项目一：Cloud Order Routing Platform
Designed Python APIs and event-driven workflows on AWS, improving order dispatch efficiency by 28%.

项目二：AI-assisted Hiring Dashboard
Built an internal hiring dashboard with Streamlit, OpenAI API and analytics pipelines for recruiter efficiency.

技能列表：
Python、Flask、FastAPI、AWS、Docker、Redis、PostgreSQL、OpenAI API、English Communication、Microservices

自我评价：
4 years of solid Python backend experience with overseas exposure, AWS certification mindset, and strong English communication skills. Able to work effectively in distributed teams. """,
    },
    {
        "name": "resume_11",
        "text": """姓名：乱码候选人
手机号：13800138011
邮箱：glitch11@example.com

教育背景：
2017.09 - 2021.06 某某大学 计算机科学与技术 本科

工作经历：
2021.07 - 2023.03 某科技公司 Python开发工程师
负责内部系统开发，但简历内容混入异常字符：▒▒▒ Python 服务、数据库同步、微服务 ??? � �

2023.04 - 至今 某创新公司 后端工程师
参与 AI 项目与自动化平台，内容存在乱码：OpenAI 接入、Kafka 消息处理、异常日志 ### @@ 乱碼 測試

项目经验：
项目一：智能流程平台
使用 Python、FastAPI、Redis，实现审批自动化，部分内容损坏：成功率 99% ��

项目二：日志分析工具
处理日志聚合、检索与告警，文本夹杂特殊字符：※§△Ω broken_text_123

技能列表：
Python、FastAPI、Redis、MySQL、Kafka、乱码测试、特殊字符、OpenAI API

自我评价：
此简历用于测试系统容错能力，包含乱码、异常符号和非标准文本结构。""",
    },
    {
        "name": "resume_12",
        "text": """姓名：图片简历候选人
手机号：13800138012
邮箱：image12@example.com

教育背景：
这是一份图片格式的简历，无法提取文字

工作经历：
这是一份图片格式的简历，无法提取文字

项目经验：
这是一份图片格式的简历，无法提取文字

技能列表：
这是一份图片格式的简历，无法提取文字

自我评价：
这是一份图片格式的简历，无法提取文字""",
    },
]


def ensure_output_dir(path: Path) -> None:
    path.mkdir(parents=True, exist_ok=True)


def detect_chinese_font() -> Path | None:
    candidates = [
        Path("C:/Windows/Fonts/msyh.ttc"),
        Path("C:/Windows/Fonts/msyh.ttf"),
        Path("C:/Windows/Fonts/simsun.ttc"),
        Path("C:/Windows/Fonts/simhei.ttf"),
        Path("/usr/share/fonts/truetype/noto/NotoSansCJK-Regular.ttc"),
        Path("/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc"),
    ]
    for path in candidates:
        if path.exists():
            return path
    return None


def create_pdf(text: str, filename: Path) -> None:
    pdf = FPDF()
    pdf.set_auto_page_break(auto=True, margin=15)
    pdf.add_page()

    font_path = detect_chinese_font()
    if font_path is None:
        raise RuntimeError("No Chinese-compatible font found for PDF generation.")

    pdf.add_font("ResumeFont", "", str(font_path))
    pdf.set_font("ResumeFont", size=12)
    pdf.multi_cell(0, 8, text)
    pdf.output(str(filename))


def create_docx(text: str, filename: Path) -> None:
    document = Document()
    for paragraph in text.splitlines():
        document.add_paragraph(paragraph)
    document.save(str(filename))


def build_output_name(index: int) -> str:
    return f"resume_{index:02d}"


def main() -> None:
    output_dir = Path("test_resumes")
    ensure_output_dir(output_dir)

    for idx, resume in enumerate(RESUMES, start=1):
        output_name = build_output_name(idx)

        if idx <= 10:
            suffix = ".pdf" if idx % 2 == 1 else ".docx"
        elif idx == 11:
            suffix = ".docx"
        else:
            suffix = ".pdf"

        output_path = output_dir / f"{output_name}{suffix}"

        if suffix == ".pdf":
            pdf_text = "此简历为图片格式" if idx == 12 else resume["text"]
            create_pdf(pdf_text, output_path)
        else:
            create_docx(resume["text"], output_path)

    print(f"Generated {len(RESUMES)} resumes in: {output_dir.resolve()}")


if __name__ == "__main__":
    main()
