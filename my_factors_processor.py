#————————————————————————————————————————————————————————————————————————————————————————————————————————————以下随机生成
'''from langchain_openai import ChatOpenAI
from dotenv import load_dotenv
from pydantic import BaseModel, Field
import json, os
from langchain.output_parsers import PydanticOutputParser
from langchain_core.prompts import PromptTemplate

class NoEscapeEncoder(json.JSONEncoder):
    def encode(self, obj):
        if isinstance(obj, str):
            return obj  # 保留所有反斜杠
        else:
            return super().encode(obj)

class BasicFactor(BaseModel):
    latex_formula: str = Field(..., description="Latex格式的股市分析因子公式")
    description: str = Field(..., description="因子公式的描述，需介绍逻辑、目的、参数")
    tags: list[str] = Field(..., description="因子的标签分类，如股市分析、公司分析等")

# 1. 定义 Pydantic 数据模型
class Output(BaseModel):
    latex_formula: str = Field(..., description="Latex格式的股市分析因子公式")
    description: str = Field(..., description="因子公式的描述，需介绍逻辑、目的、参数")
    tags: list[str] = Field(..., description="因子的标签分类，如股市分析、公司分析等")

# 2. 初始化解析器
parser = PydanticOutputParser(pydantic_object=Output)

# 3. 构建正确的提示模板
prompt_template = """你是一个量化经济分析大师，你需要根据一下量化分析的因子公式对其提供详细的描述和标签分类。
要求：
- latex_formula: 必须提供Latex格式的股市分析因子公式
- description: 必须提供因子公式的描述，需介绍逻辑、目的、参数
- tags: 必须提供因子的标签分类，如股市分析、公司分析等

请严格按照以下格式输出：
{format_instructions}

请开始生成因子公式："""

# 正确注入格式指令到模板
prompt = PromptTemplate(
    template=prompt_template,
    input_variables=[],
    partial_variables={"format_instructions": parser.get_format_instructions()}
)

load_dotenv()

SUCCESS_TARGET = 1  # 目标成功次数
MAX_ATTEMPTS = 60   # 最大尝试次数
data_list = []      # 存储成功结果的列表
success_count = 0   # 成功计数器
attempt_count = 0   # 总尝试次数计数器

# 4. 初始化模型
model = ChatOpenAI(
    openai_api_key=os.getenv("ALIYUN_API_KEY"),
    openai_api_base=os.getenv("ALIYUN_API_BASE"),
    model_name="deepseek-r1",
    temperature=0.1
)

print("开始生成因子公式...")

while success_count < SUCCESS_TARGET and attempt_count < MAX_ATTEMPTS:
    attempt_count += 1
    try:
        # 使用完整的prompt生成响应
        formatted_prompt = prompt.format()
        response = model.invoke(formatted_prompt)
        raw_output = response.content.strip()
        
        print(f"第 {attempt_count} 次尝试原始输出：{raw_output}")
        
        # 解析输出
        parsed_data = parser.parse(raw_output)
        data_list.append(parsed_data.dict())
        success_count += 1
        print(f"✅ 第 {success_count} 次成功！结果已保存。")
        print("当前数据：", parsed_data.dict())
        
    except Exception as e:
        print(f"❌ 第 {attempt_count} 次尝试失败：{str(e)}")
        if 'raw_output' in locals():
            print("原始输出：", raw_output[:500])

print("\n===== 最终结果 =====")
print(f"目标成功次数：{SUCCESS_TARGET}，实际成功次数：{success_count}")
print(f"总尝试次数：{attempt_count}")

# 5. 写入 JSONL 文件（修正后的部分）
if data_list:
    print(f"准备写入 {len(data_list)} 条数据到文件...")
    with open("basic_factors.jsonl", "w", encoding="utf-8") as f:
        for data in data_list:
            try:
                # 验证数据格式
                valid_factor = BasicFactor(**data)
                json_str = json.dumps(
                    valid_factor.dict(),
                    cls=NoEscapeEncoder,
                    ensure_ascii=False
                )
                f.write(json_str + "\n")
                print(f"✅ 成功写入数据：{data['latex_formula'][:50]}...")
            except Exception as e:
                print(f"❌ 数据验证失败：{e}，跳过该数据：{data}")
    
    print(f"✅ 数据已成功写入 basic_factors.jsonl 文件")
else:
    print("⚠️ 无数据可写入文件！")'''






#——————————————————————————————————————————————————————————————————————————————————————————————————————————以下废

'''from langchain_openai import ChatOpenAI
from dotenv import load_dotenv
from pydantic import BaseModel, Field
import json, os
from langchain.output_parsers import PydanticOutputParser
from langchain_core.prompts import PromptTemplate

class NoEscapeEncoder(json.JSONEncoder):
    def encode(self, obj):
        if isinstance(obj, str):
            return obj  # 保留所有反斜杠
        else:
            return super().encode(obj)

class BasicFactor(BaseModel):
    latex_formula: str = Field(..., description="Latex格式的股市分析因子公式")
    description: str = Field(..., description="因子公式的描述，需介绍逻辑、目的、参数")
    tags: list[str] = Field(..., description="因子的标签分类，如股市分析、公司分析等")

# 1. 定义 Pydantic 数据模型
''''''class Output(BaseModel):
    latex_formula: str = Field(..., description="Latex格式的股市分析因子公式")
    description: str = Field(..., description="因子公式的描述，需介绍逻辑、目的、参数")
    tags: list[str] = Field(..., description="因子的标签分类，如股市分析、公司分析等")'''

'''# 2. 初始化解析器
parser = PydanticOutputParser(pydantic_object=BasicFactor)


load_dotenv()

SUCCESS_TARGET = 285  # 目标成功次数
MAX_ATTEMPTS = 360   # 最大尝试次数
data_list = []      # 存储成功结果的列表
success_count = 0   # 成功计数器
attempt_count = 0   # 总尝试次数计数器

# 4. 初始化模型
model = ChatOpenAI(
    openai_api_key=os.getenv("ALIYUN_API_KEY"),
    openai_api_base=os.getenv("ALIYUN_API_BASE"),
    model_name="deepseek-r1",
    temperature=0.1
)
print("开始生成因子公式...")

# 3. 构建正确的提示模板
prompt_template = """你是一个量化经济分析大师，对于{factor}，生成公式，并提供详细的描述和标签分类。
要求：
- latex_formula: 必须提供Latex格式的股市分析因子公式
- description: 必须提供因子公式的描述，需介绍逻辑、目的、参数
- tags: 必须提供因子的标签分类，如股市分析、公司分析等

请严格按照以下格式输出：
{format_instructions}
请开始生成因子公式："""

# 正确注入格式指令到模板
prompt = PromptTemplate(
    template=prompt_template,
    input_variables=["factor"],
    partial_variables={"format_instructions": parser.get_format_instructions()}
)

with open('basic_formula_seed.txt', 'r', encoding='utf-8') as file:
    lines = [line.strip() for line in file if line.strip()]
    for factor in lines:
        while success_count < SUCCESS_TARGET and attempt_count < MAX_ATTEMPTS:
            attempt_count += 1
            try:
                # 使用完整的prompt生成响应
                formatted_prompt = prompt.format(factor=factor)
                response = model.invoke(formatted_prompt)
                raw_output = response.content.strip()
                
                print(f"第 {attempt_count} 次尝试原始输出：{raw_output}")
                
                # 解析输出
                parsed_data = parser.parse(raw_output)
                data_list.append(parsed_data)
                success_count += 1
                print(f"✅ 第 {success_count} 次成功！结果已保存。")
                print("当前数据：", parsed_data)
                
            except Exception as e:
                print(f"❌ 第 {attempt_count} 次尝试失败：{str(e)}")
                if 'raw_output' in locals():
                    print("原始输出：", raw_output[:500])


# 5. 写入 JSONL 文件（修正后的部分）
if data_list:
    print(f"准备写入 {len(data_list)} 条数据到文件...")
    with open("basic_factors.jsonl", "w", encoding="utf-8") as f:
        for data in data_list:
            try:
                #确保字典
                if isinstance(data, BaseModel):
                    data_dict = data.model_dump()
                else:
                        data_dict = data
                # 验证数据格式
                #valid_factor = BasicFactor(**data)
                json_str = json.dumps(
                    data_dict,
                    cls=NoEscapeEncoder,
                    ensure_ascii=False
                )
                f.write(json_str + "\n")
                print(f"✅ 成功写入 {len(data_list)} 条数据到 basic_factors.jsonl")
            except Exception as e:
                print(f"❌ 数据验证失败：{e}，跳过该数据：{data}")
    
else:
    print("⚠️ 无数据可写入文件！")

if __name__ == "__main__":
    main()  '''

#________________________________________________________________________________________--以下根据txt生成

'''
from langchain_openai import ChatOpenAI
from dotenv import load_dotenv
from pydantic import BaseModel, Field
import json, os
from langchain.output_parsers import PydanticOutputParser
from langchain_core.prompts import PromptTemplate

class NoEscapeEncoder(json.JSONEncoder):
    def encode(self, obj):
        if isinstance(obj, str):
            return obj  # 保留所有反斜杠
        else:
            return super().encode(obj)

class BasicFactor(BaseModel):
    latex_formula: str = Field(..., description="Latex格式的股市分析因子公式")
    description: str = Field(..., description="因子公式的描述，需介绍因子名称，逻辑、目的、参数")
    tags: list[str] = Field(..., description="因子的标签分类，如股市分析、公司分析等")

# 初始化解析器
parser = PydanticOutputParser(pydantic_object=BasicFactor)

load_dotenv()

SUCCESS_TARGET = 285  # 目标成功次数
MAX_ATTEMPTS = 360   # 最大尝试次数
data_list = []      # 存储成功结果的列表
success_count = 0   # 成功计数器
attempt_count = 0   # 总尝试次数计数器

# 初始化模型
model = ChatOpenAI(
    openai_api_key=os.getenv("ALIYUN_API_KEY"),
    openai_api_base=os.getenv("ALIYUN_API_BASE"),
    model_name="deepseek-r1",
    temperature=0.1
)
print("开始生成因子公式...")

# 构建提示模板
prompt_template = """你是一个量化经济分析大师，对于{factor}，生成公式，并提供详细的描述和标签分类。
要求：
- latex_formula: 必须提供Latex格式的股市分析因子公式
- description: 必须提供因子公式的描述，需介绍逻辑、目的、参数
- tags: 必须提供因子的标签分类，如股市分析、公司分析等

请严格按照以下格式输出：
{format_instructions}
请开始生成因子公式："""

# 正确注入格式指令到模板
prompt = PromptTemplate(
    template=prompt_template,
    input_variables=["factor"],
    partial_variables={"format_instructions": parser.get_format_instructions()}
)

# 读取因子文件
with open('basic_formula_seed.txt', 'r', encoding='utf-8') as file:
    lines = [line.strip() for line in file if line.strip()]
    
    # 为每个因子生成数据
    for factor in lines:
        # 重置尝试计数器
        attempt_count = 0
        
        while success_count < SUCCESS_TARGET and attempt_count < MAX_ATTEMPTS:
            attempt_count += 1
            try:
                # 使用完整的prompt生成响应
                formatted_prompt = prompt.format(factor=factor)
                response = model.invoke(formatted_prompt)
                raw_output = response.content.strip()
                
                print(f"第 {attempt_count} 次尝试原始输出：{raw_output}")
                
                # 解析输出
                parsed_data = parser.parse(raw_output)
                data_list.append(parsed_data)
                success_count += 1
                print(f"✅ 第 {success_count} 次成功！结果已保存。")
                print("当前数据：", parsed_data)
                
                # 成功生成后跳出循环
                break
                
            except Exception as e:
                print(f"❌ 第 {attempt_count} 次尝试失败：{str(e)}")
                if 'raw_output' in locals():
                    print("原始输出：", raw_output[:500])

# 写入 JSONL 文件
if data_list:
    print(f"准备写入 {len(data_list)} 条数据到文件...")
    with open("basic_factors.jsonl", "w", encoding="utf-8") as f:
        for data in data_list:
            try:
                # 确保处理的是字典
                if isinstance(data, BaseModel):
                    data_dict = data.model_dump()
                else:
                    data_dict = data
                
                # 序列化为 JSON
                json_str = json.dumps(
                    data_dict,
                    cls=NoEscapeEncoder,
                    ensure_ascii=False
                )
                f.write(json_str + "\n")
                
                # 打印成功信息
                formula = data_dict.get('latex_formula', '')
                print(f"✅ 成功写入数据：{formula[:50]}...")
                
            except Exception as e:
                print(f"❌ 数据验证失败：{e}，跳过该数据：{data}")
    
    print(f"✅ 数据已成功写入 basic_factors.jsonl 文件")
else:
    print("⚠️ 无数据可写入文件！") '''


#——————————————————————————————————————————————————————————————————————————————————————————————————————————以下根据已有组成复合再生成

'''
from langchain_openai import ChatOpenAI
from dotenv import load_dotenv
from pydantic import BaseModel, Field
import json, os
from langchain.output_parsers import PydanticOutputParser
from langchain_core.prompts import PromptTemplate
import random

class NoEscapeEncoder(json.JSONEncoder):
    def encode(self, obj):
        if isinstance(obj, str):
            return obj  # 保留所有反斜杠
        else:
            return super().encode(obj)

class BasicFactor(BaseModel):
    latex_formula: str = Field(..., description="Latex格式的股市分析因子公式")
    description: str = Field(..., description="因子公式的描述，需介绍因子名称，逻辑、目的、参数")
    tags: list[str] = Field(..., description="因子的标签分类，如股市分析、公司分析等")

# 初始化解析器
parser = PydanticOutputParser(pydantic_object=BasicFactor)

load_dotenv()

SUCCESS_TARGET = 300  # 目标成功次数
MAX_ATTEMPTS = 360   # 最大尝试次数
data_list = []      # 存储成功结果的列表
success_count = 0   # 成功计数器
attempt_count = 0   # 总尝试次数计数器

# 初始化模型
model = ChatOpenAI(
    openai_api_key=os.getenv("ALIYUN_API_KEY"),
    openai_api_base=os.getenv("ALIYUN_API_BASE"),
    model_name="deepseek-r1",
    temperature=0.1
)
print("开始生成因子公式...")

# 构建提示模板
prompt_template = """你是一个量化经济分析大师，根据这几个公式{factor}，生成复合因子公式，并提供详细的描述和标签分类。
要求：
- latex_formula: 必须提供Latex格式的股市分析因子公式
- description: 必须提供因子公式的描述，需介绍逻辑、目的、参数
- tags: 必须提供因子的标签分类，如股市分析、公司分析等

请严格按照以下格式输出：
{format_instructions}
请开始生成因子公式："""

# 正确注入格式指令到模板
prompt = PromptTemplate(
    template=prompt_template,
    input_variables=["factor"],
    partial_variables={"format_instructions": parser.get_format_instructions()}
)

def random_sample_from_list(lines):
    """
    从列表 lines 中随机抽取 4 到 8 个元素并返回
    参数:
    lines: 待抽取的列表
    返回:
    包含随机抽取元素的列表
    """
    # 确保列表不为空
    if not lines:
        return []
    
    # 随机确定要抽取的元素数量，范围在 4 到 8 之间
    k = random.randint(5, min(10, len(lines)))  # 防止列表长度小于 4
    # 使用 random.sample 进行无放回随机抽样
    sampled_elements = random.sample(lines, k)
    return sampled_elements

# 读取因子文件
with open('basic_formula_seed.txt', 'r', encoding='utf-8') as file:
    lines = [line.strip() for line in file if line.strip()]
        
    while success_count < SUCCESS_TARGET and attempt_count < MAX_ATTEMPTS:
        attempt_count += 1
        try:
            # 使用完整的prompt生成响应
            factor = random_sample_from_list(lines)
            formatted_prompt = prompt.format(factor=factor)
            response = model.invoke(formatted_prompt)
            raw_output = response.content.strip()
            
            print(f"第 {attempt_count} 次尝试原始输出：{raw_output}")
            
            # 解析输出
            parsed_data = parser.parse(raw_output)
            data_list.append(parsed_data)
            success_count += 1
            print(f"✅ 第 {success_count} 次成功！结果已保存。")
            print("当前数据：", parsed_data)
            
            # 成功生成后跳出循环
            continue
            
        except Exception as e:
            print(f"❌ 第 {attempt_count} 次尝试失败：{str(e)}")
            if 'raw_output' in locals():
                print("原始输出：", raw_output[:500])

# 写入 JSONL 文件
if data_list:
    print(f"准备写入 {len(data_list)} 条数据到文件...")
    with open("mutil_factors.jsonl", "w", encoding="utf-8") as f:
        for data in data_list:
            try:
                # 确保处理的是字典
                if isinstance(data, BaseModel):
                    data_dict = data.model_dump()
                else:
                    data_dict = data
                
                # 序列化为 JSON
                json_str = json.dumps(
                    data_dict,
                    cls=NoEscapeEncoder,
                    ensure_ascii=False
                )
                f.write(json_str + "\n")
                
                # 打印成功信息
                formula = data_dict.get('latex_formula', '')
                print(f"✅ 成功写入数据：{formula[:50]}...")
                
            except Exception as e:
                print(f"❌ 数据验证失败：{e}，跳过该数据：{data}")
    
    print(f"✅ 数据已成功写入 mutil_factors.jsonl 文件")
else:
    print("⚠️ 无数据可写入文件！") '''


#___________________________________________________________________________________________________

from langchain_openai import ChatOpenAI
from dotenv import load_dotenv
from pydantic import BaseModel, Field
import json, os
from langchain.output_parsers import PydanticOutputParser
from langchain_core.prompts import PromptTemplate
import random
import threading
from concurrent.futures import ThreadPoolExecutor
from queue import Queue
import socket
# 线程锁和队列配置
write_lock = threading.Lock()
task_queue = Queue()
BATCH_SIZE = 10  # 每批次处理数量
MAX_WORKERS = 4  # 最大线程数

class NoEscapeEncoder(json.JSONEncoder):
    def encode(self, obj):
        if isinstance(obj, str):
            return obj  # 保留所有反斜杠
        else:
            return super().encode(obj)

class BasicFactor(BaseModel):
    latex_formula: str = Field(..., description="Latex格式的股市分析因子公式")
    description: str = Field(..., description="因子公式的描述，需介绍因子名称，逻辑、目的、参数")
    tags: list[str] = Field(..., description="因子的标签分类，如股市分析、公司分析等")

# 初始化解析器
parser = PydanticOutputParser(pydantic_object=BasicFactor)

load_dotenv()

SUCCESS_TARGET = 100  # 目标成功次数
MAX_ATTEMPTS = 200  # 最大尝试次数
data_list = []      # 存储成功结果的列表
success_count = 0   # 成功计数器
attempt_count = 0   # 总尝试次数计数器

# 初始化模型
import os
from dotenv import load_dotenv
from langchain_openai import ChatOpenAI

# 加载环境变量
load_dotenv()
# 检查环境变量是否成功加载
api_key = os.getenv("OPENAI_API_KEY")
api_base = os.getenv("OPENAI_API_BASE")

if not api_key:
    raise ValueError("❌ 未找到 OPENAI_API_KEY。请检查 .env 文件或系统环境变量。")
if not api_base:
    raise ValueError("❌ 未找到 OPENAI_API_BASE。请检查 .env 文件或系统环境变量。")

print(f"✅ API 密钥加载成功: {api_key[:10]}...")
print(f"✅ API 基础地址: {api_base}")

# 初始化模型
model = ChatOpenAI(
    api_key=api_key,
    openai_api_base=api_base,
    model_name="deepseek-chat",
    temperature=0.1
)
'''
model = ChatOpenAI(
    openai_api_key=os.getenv("API_KEY"),
    openai_api_base=os.getenv("API_BASE"),
    model_name="deepseek-r1",
    temperature=0.1
)'''
print("开始生成因子公式...")

# 构建提示模板
prompt_template = """你是一个量化经济分析大师，根据这几个公式{factor}，生成复合因子公式，并提供详细的描述和标签分类。
要求：
- latex_formula: 必须提供Latex格式的股市分析因子公式
- description: 必须提供因子公式的描述，需介绍逻辑、目的、参数
- tags: 必须提供因子的标签分类,如股市分析、公司分析等

请严格按照以下格式输出:
{format_instructions}
请开始生成因子公式："""

# 正确注入格式指令到模板
prompt = PromptTemplate(
    template=prompt_template,
    input_variables=["factor"],
    partial_variables={"format_instructions": parser.get_format_instructions()}
)

def random_sample_from_list(lines):
    """从列表中随机抽取4-8个元素"""
    if not lines:
        return []
    k = random.randint(5, min(10, len(lines)))
    return random.sample(lines, k)

def process_batch(batch_lines):
    """处理批量生成任务"""
    global success_count, attempt_count
    for factor in batch_lines:
        attempt_count += 1
        try:
            formatted_prompt = prompt.format(factor=factor)
            response = model.invoke(formatted_prompt)
            raw_output = response.content.strip()
            
            print(f"线程 {threading.current_thread().name} 处理结果：{raw_output[:100]}...")
            
            # 解析输出
            parsed_data = parser.parse(raw_output)
            with write_lock:
                data_list.append(parsed_data)
                success_count += 1
                # 实时写入文件
                with open("mutil_factors.jsonl", "a", encoding="utf-8") as f:
                    json_str = json.dumps(
                        parsed_data.model_dump(),
                        cls=NoEscapeEncoder,
                        ensure_ascii=False
                    )
                    f.write(json_str + "\n")
            print(f"✅ 线程 {threading.current_thread().name} 成功写入数据")
            
        except Exception as e:
            print(f"❌ 线程 {threading.current_thread().name} 第 {attempt_count} 次失败：{str(e)}")
            if 'raw_output' in locals():
                print("原始输出：", raw_output[:500])

def check_internet():
    try:
        socket.create_connection(("https://api.deepseek.com", 80), timeout=5)
        return True
    except OSError:
        return False

if not check_internet():
    print("❌ 网络不可用，请检查物理连接或切换网络")


from openai import OpenAI
client = OpenAI(
    api_key=os.getenv("OPENAI_API_KEY"),
    base_url=os.getenv("OPENAI_API_BASE"),
)
try:
    response = client.chat.completions.create(
        model="deepseek-chat",
        messages=[{"role": "user", "content": "Test connection"}],
        timeout=30
    )
    print("✅ API 调用成功")
except Exception as e:
    print(f"❌ API 调用失败: {e}")


# 读取因子文件
with open('basic_formula_seed.txt', 'r', encoding='utf-8') as file:
    lines = [line.strip() for line in file if line.strip()]

# 分批次提交任务
with ThreadPoolExecutor(max_workers=MAX_WORKERS) as executor:
    while success_count < SUCCESS_TARGET and attempt_count < MAX_ATTEMPTS:
        # 动态生成批次任务
        batch = random_sample_from_list(lines)
        if not batch:
            break
        executor.submit(process_batch, batch)

# 最终写入文件
print(f"\n✅ 共生成 {success_count}/{SUCCESS_TARGET} 条数据")
if data_list:
    print(f"准备写入最终文件...")
    with open("mutil_factors.jsonl", "w", encoding="utf-8") as f:
        for data in data_list:
            try:
                data_dict = data.model_dump()
                json_str = json.dumps(
                    data_dict,
                    cls=NoEscapeEncoder,
                    ensure_ascii=False
                )
                f.write(json_str + "\n")
            except Exception as e:
                print(f"最终写入失败：{e}")
else:
    print("⚠️ 无有效数据生成")