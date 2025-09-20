from docling.datamodel.pipeline_options import PdfPipelineOptions, PictureDescriptionVlmOptions
from docling.document_converter import DocumentConverter, InputFormat,PdfFormatOption

import os

# 1. 强制使用本地缓存，不访问网络
os.environ["TRANSFORMERS_OFFLINE"] = "1"
os.environ["HF_DATASETS_OFFLINE"] = "1"

# 2. 使用模拟的远程仓库ID（与缓存目录对应）
# 格式："ibm-granite/granite-docling-258M"（匹配缓存文件夹的 models--ibm-granite--granite-docling-258M）
model_repo_id = "ibm-granite/granite-docling-258M"
# The source document
DOC_SOURCE = "attention is all you need.pdf"
# 3. 初始化PDF处理选项
pipeline_options = PdfPipelineOptions()
pipeline_options.do_picture_description = True
pipeline_options.images_scale = 2.0
pipeline_options.generate_picture_images = True

# 4. 配置模型选项（使用模拟的远程ID，实际会加载本地缓存）
pipeline_options.picture_description_options = PictureDescriptionVlmOptions(
    repo_id=model_repo_id,  # 符合"用户名/仓库名"格式，通过校验
    prompt="Describe the image in three sentences. Be concise and accurate.",
    generation_config={"max_new_tokens": 200, "do_sample": False}
)

# 5. 转换文档（替换为你的PDF路径）

converter = DocumentConverter(
    format_options={
        InputFormat.PDF: PdfFormatOption(pipeline_options=pipeline_options)
    }
)

# 4. 执行转换 + 保存结果（捕获异常，显示详细错误）
try:
    # 转换文档（限制前3页，测试更快；删除 max_num_pages 可转全部）
    print("🚀 开始转换文档，请稍候... (模型首次运行时可能需要下载，耗时较长)")
    convert_result = converter.convert(
        source=DOC_SOURCE,
        max_num_pages=3,  # 测试用：先转前3页，熟悉后可删除
        raises_on_error=True
    )
    
    # 获取转换后的文档对象
    doc = convert_result.document
    
    # 保存为 Markdown（公式自动转 LaTeX，表格结构化）
    doc.save_as_markdown("output.md")
    print("✅ 转换成功！Markdown 已保存到：output.md")
    
    # （可选）保存为 HTML（浏览器打开可看原文档布局）
    doc.save_as_html("output.html")
    print("✅ HTML 已保存到：output.html")

except Exception as e:
    # 打印详细错误信息，方便排查（如 URL 无效、模型下载失败等）
    print(f"\n❌ 转换出错：{str(e)}")
    print("\n🔍 错误排查提示：")
    print("1. 检查 input_doc URL 或路径是否正确且可访问。")
    print("2. 确保网络连接正常，以便下载所需的模型文件。")
    print("3. 确认 docling 库及其依赖已正确安装。")