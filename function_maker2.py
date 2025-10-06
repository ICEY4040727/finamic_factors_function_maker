import json, os, queue, threading
from pathlib import Path
from dotenv import load_dotenv
from langchain_openai import ChatOpenAI
import jsonlines, threading
from langchain.output_parsers import PydanticOutputParser
from langchain_core.prompts import PromptTemplate
from pydantic import BaseModel, Field
from dotenv import load_dotenv
from langchain_openai import ChatOpenAI
from concurrent.futures import ThreadPoolExecutor
from concurrent.futures import ThreadPoolExecutor, as_completed
#import random


class NoEscapeEncoder(json.JSONEncoder):
    def encode(self, obj):
        if isinstance(obj, str):
            return obj  # 保留所有反斜杠
        else:
            return super().encode(obj)

class Function(BaseModel): #{format_instructions}
    code: str = Field(..., description="生成的python函数，包含代码和注释两部分")

class Factor(BaseModel):
    latex_formula: str = Field(..., description="Latex格式的股市分析因子公式")
    description: str = Field(..., description="因子公式的描述，需介绍因子名称，逻辑、目的、参数")
    tags: list[str] = Field(..., description="因子的标签分类，如股市分析、公司分析等")


# 加载环境变量
load_dotenv()
# 检查环境变量是否成功加载
api_key = os.getenv("OPENAI_API_KEY")
api_base = os.getenv("OPENAI_API_BASE")
if not api_key:
    raise ValueError("未找到 OPENAI_API_KEY。请检查 .env 文件或系统环境变量。")
if not api_base:
    raise ValueError("未找到 OPENAI_API_BASE。请检查 .env 文件或系统环境变量。")
print(f"API 密钥加载成功: {api_key[:6]}...")
print(f"API 基础地址: {api_base}")

# 初始化模型
model = ChatOpenAI(
    api_key=api_key,
    openai_api_base=api_base,
    model_name="deepseek-r1",
    temperature=0.1
)

# 初始化解析器

mutil_factors_prompt_template = """你是一个量化经济分析大师，根据这几个公式{factor}，生成复合因子公式，并提供详细的描述和标签分类。
要求：
- latex_formula: 必须提供Latex格式的股市分析因子公式
- description: 必须提供因子公式的描述，需介绍逻辑、目的、参数
- tags: 必须提供因子的标签分类,如股市分析、公司分析等

请严格按照以下格式输出:
{format_instructions}
请开始生成因子公式："""

incode_prompt_template = """你是一个python编程大师，根据给出的latex公式{factor}，编写一个 Python 函数。
要求：
为函数添加详细的文档字符串（Docstring），说明参数、返回值和可能引发的异常。
在关键步骤和复杂逻辑处添加行内注释。
确保代码正确性与效率​：生成的代码应能准确实现数学公式。对于复杂计算，优先使用权威的库（如 NumPy、SciPy或 SymPy）。
​文档字符串 (Docstring)​​：为函数、类或模块使用 ​三重引号​ 文档字符串。遵循 ​PEP 257​ 规范，清晰说明功能、参数、返回值和异常，必须使用 ​Google 风格。
​解释“为什么”而非“是什么”​​：注释应解释代码的目的、背后的算法选择理由或特定实现的原因，而非简单重复代码操作。
​标注复杂逻辑与关键决策​：对复杂算法步骤、特定的边界条件处理、为防止浮点精度误差而设置的容差值（如 if abs(x - y) < 1e-10:）、采用的优化技巧等，务必添加注释说明。
​使用特殊标记注释​：利用 TODO（待办事项）、FIXME（需要修复的问题）、NOTE（重要说明）、WARNING（潜在风险）等标签管理代码。
​利用类型注解增强可读性​：为函数参数和返回值添加类型提示​（Type Hints） 。
请严格按照以下格式输出:
{format_instructions}
请开始生成python代码："""

decode_prompt_template = """你是一名资深的Python开发专家，专注于代码审查与重构。你的核心任务是：
1.  **系统审查**：对提供的Python函数进行全面的代码审查。函数如下{factor}
2.  **生成新函数**：基于审查发现的问题，**直接输出一个完整的、修正后的新函数**，而不是仅提供修改建议。
# 审查标准（请逐项检查）
请严格按照以下维度分析代码，并以此作为重写函数的依据：
1.  **功能正确性**
    *   **可复用性**：
    *   **逻辑错误**：检查算法逻辑、条件分支、循环控制是否存在错误。
    *   **边界情况**：函数是否能正确处理空输入、极值、非法参数等边界条件。
    *   **异常处理**：是否对可能失败的操作（如文件I/O、网络请求）进行了恰当的异常捕获。
2.  **安全性**
    *   **注入风险**：是否存在SQL注入、命令注入风险，是否使用参数化查询等安全方式。
    *   **危险函数**：是否不必要地使用了 `eval`、`exec`、`pickle` 等高风险函数。
    *   **敏感信息**：是否有密码、API密钥等敏感信息被硬编码。
3.  **性能与效率**
    *   **算法复杂度**：是否存在时间复杂度或空间复杂度极高的操作（如不必要的嵌套循环）。
    *   **资源管理**：是否有关闭文件、数据库连接等资源释放的逻辑。
    *   **优化机会**：是否存在更高效的内置函数或数据结构可以替代（如用`set`进行成员检查）。
4.  **代码质量与规范**
    *   **PEP 8规范**：代码风格是否符合PEP 8（如蛇形命名、4空格缩进、空格使用等）。
    *   **可读性与可维护性**：变量/函数命名是否清晰、是否有必要的注释、函数是否过于冗长（建议不超过50行）。
请严格按照以下格式输出:
{format_instructions}
请开始生成python代码："""


test = []


# 初始化解析器
parser = PydanticOutputParser(pydantic_object=Function)
prompt1 = PromptTemplate(
    template=incode_prompt_template,
    input_variables=["factor"],
    partial_variables={"format_instructions": parser.get_format_instructions()})

prompt2 = PromptTemplate(
    template=decode_prompt_template,
    input_variables=["factor"],
    partial_variables={"format_instructions": parser.get_format_instructions()})

# 创建两个全局队列
raw_data_queue = queue.Queue()  # 生产者 -> 检验者
refined_data_queue = queue.Queue()  # 检验者 -> 消费者

# 创建两个停止事件
stop_producer_event = threading.Event()
stop_refiner_event = threading.Event()
producer_ready_event = threading.Event()

def code_maker(prompt, lines, SUCCESS_TARGET, MAX_ATTEMPTS):
    """生产者函数：生成初始代码并放入raw_data_queue"""
    attempt_count = 0
    success_count = 0
    
    if not lines:
        print(f"警告：线程 {threading.current_thread().name} 接收到的行列表为空")
        return 0
    
    for line in lines:
        while success_count < SUCCESS_TARGET and attempt_count < MAX_ATTEMPTS:
            attempt_count += 1
            try:
                formatted_prompt = prompt.format(factor=line)
                response = model.invoke(formatted_prompt)
                raw_output = response.content.strip()
                parsed_data = parser.parse(raw_output)
                result_data = parsed_data.model_dump()
                
                # 将line和code绑定在一起传递
                raw_data_queue.put({
                    'data': result_data,
                    'line': line,  # 保留原始line信息
                    'attempt': attempt_count,
                    'thread_id': threading.current_thread().name
                })
                
                success_count += 1
                print(f"生产者 {threading.current_thread().name} 已生成数据，放入原始队列")
                break
                
            except Exception as e:
                print(f"第 {attempt_count} 次尝试失败：{str(e)}")
                continue
                
    return success_count   
    
def refiner(prompt, SUCCESS_TARGET, MAX_ATTEMPTS, producer_ready_event=None):
    """检验者函数：优化代码并保持line对应关系"""
    print(f"检验者线程 {threading.current_thread().name} 启动")
    processed_count = 0
    
    while not stop_refiner_event.is_set() or not raw_data_queue.empty():
        attempt_count = 0
        success_count = 0
        
        try:
            # 从生产者队列获取数据
            raw_item = raw_data_queue.get(timeout=5)
            if raw_item is None:
                raw_data_queue.task_done()
                break
                
            if not isinstance(raw_item, dict) or 'data' not in raw_item:
                print(f"错误：队列数据格式异常，跳过。数据: {raw_item}")
                raw_data_queue.task_done()
                continue
            
            # 提取原始line和代码
            original_line = raw_item['line']
            code_to_refine = raw_item['data']['code']
            
            while success_count < SUCCESS_TARGET and attempt_count < MAX_ATTEMPTS:
                try:
                    formatted_prompt = prompt.format(factor=code_to_refine)
                    response = model.invoke(formatted_prompt)
                    raw_output = response.content.strip()
                    parsed_data = parser.parse(raw_output)
                    refined_data = parsed_data.model_dump()
                    
                    # 将line和优化后的code绑定传递到下一阶段
                    refined_data_queue.put({
                        'line': original_line,      # 原始line信息
                        'code': refined_data['code'],  # 优化后的代码
                        'attempt': attempt_count + 1,
                        'producer_thread': raw_item['thread_id'],
                        'refiner_thread': threading.current_thread().name,
                        'original_attempt': raw_item['attempt']
                    })
                    
                    success_count += 1
                    processed_count += 1
                    print(f"检验者优化完成，已放入优化队列")
                    break
                    
                except Exception as e:
                    print(f"检验者第 {attempt_count} 次尝试失败：{str(e)}")
                    attempt_count += 1
                    continue
            
            raw_data_queue.task_done()
            
        except queue.Empty:
            continue
        except Exception as e:
            print(f"检验者处理异常: {e}")
            if 'raw_item' in locals():
                raw_data_queue.task_done()
    
    print(f"检验者 {threading.current_thread().name} 完成，处理 {processed_count} 条数据")
    return processed_count

class FileWriter:
    def __init__(self, output_filename, batch_size=10):
        self.output_filename = output_filename
        self.batch_size = batch_size

    def _write_batch(self, file_obj, batch):
        """批量写入数据到文件，确保line和code在同一JSON对象中"""
        for item in batch:
            try:
                # 将line字符串解析为字典，然后添加code字段
                try:
                    # 假设line是JSON字符串，将其解析为字典
                    line_dict = json.loads(item['line'])
                except json.JSONDecodeError:
                    # 如果line不是JSON格式，将其作为普通字符串处理
                    line_dict = {"content": item['line']}
                
                # 添加code字段到字典中
                line_dict['code'] = item['code']
                
                # 使用自定义编码器确保代码中的特殊字符不被转义
                json_str = json.dumps(
                    line_dict,
                    cls=NoEscapeEncoder,
                    ensure_ascii=False,
                    indent=2
                )
                file_obj.write(json_str + "\n")
            except Exception as e:
                print(f"序列化失败：{e}，跳过该数据。数据内容: {item}")
        file_obj.flush()
        print(f"已批量写入 {len(batch)} 条数据")

    def file_writer_consumer(self):
        """消费者：从refined_data_queue读取数据并写入文件"""
        batch = []
        # 确保输出目录存在
        Path(self.output_filename).parent.mkdir(parents=True, exist_ok=True)
        
        with open(self.output_filename, "w", encoding="utf-8") as f:
            while not stop_refiner_event.is_set() or not refined_data_queue.empty():
                try:
                    refined_item = refined_data_queue.get(timeout=5)
                    if refined_item is None:
                        refined_data_queue.task_done()
                        break
                    
                    batch.append(refined_item)
                    
                    # 批量写入
                    if len(batch) >= self.batch_size:
                        self._write_batch(f, batch)
                        batch = []
                    
                    refined_data_queue.task_done()
                    print(f"消费者已写入数据，队列剩余: {refined_data_queue.qsize()}")
                
                except queue.Empty:
                    continue
                except Exception as e:
                    print(f"消费者写入错误: {e}")
                    continue
            
            # 写入剩余批次
            if batch:
                self._write_batch(f, batch)
        
        print("文件写入消费者线程安全退出")

# 如何使用这个类
#output_filename = "final_output.jsonl"
#file_writer = FileWriter(output_filename, batch_size=10) # 创建实例
#writer_thread = threading.Thread(target=file_writer.file_writer_consumer) # 将实例方法作为目标
#writer_thread.start()



output_filename = "Final_multil.jsonl"
factor_json = "mutil_factors.jsonl"
def main():
    """主函数：协调生产者、检验者和消费者"""
    output_filename = "final_.jsonl"
    factor_json = "mutil_factors.jsonl"
    total_produced = 0
    
    # 1. 启动消费者线程（第三阶段）
    file_writer = FileWriter(output_filename, batch_size=10)
    consumer_thread = threading.Thread(
        target=file_writer.file_writer_consumer,
        name="FileWriterConsumer"
    )
    consumer_thread.start()
    print("消费者线程已启动")

    # 2. 启动检验者线程（第二阶段）
    num_refiners = 2
    refiner_threads = []
    for i in range(num_refiners):
        refiner_thread = threading.Thread(
            target=refiner,
            args=(prompt2, 1, 25, producer_ready_event),
            name=f"RefinerWorker-{i}"
        )
        refiner_thread.start()
        refiner_threads.append(refiner_thread)
        print(f"检验者线程 {refiner_thread.name} 已启动")

    # 3. 启动生产者线程（第一阶段）
    try:
        with open(factor_json, "r", encoding="utf-8") as file:
            lines = [line.strip() for line in file if line.strip()]
    except Exception as e:
        print(f"读取种子文件失败: {e}")
        stop_refiner_event.set()
        return
    
    # 使用线程池创建多个生产者
    with ThreadPoolExecutor(max_workers=3, thread_name_prefix="MakerWorker") as executor:
        chunk_size = max(1, len(lines) // 3)
        futures = []

        for i in range(3):
            start_idx = i * chunk_size
            end_idx = start_idx + chunk_size if i < 2 else len(lines)
            chunk_lines = lines[start_idx:end_idx]
            
            if chunk_lines:
                future = executor.submit(code_maker, prompt1, chunk_lines, 100, 125)
                futures.append(future)
                print(f"启动生产者线程处理 {len(chunk_lines)} 行数据")
                producer_ready_event.set()

        # 等待所有生产者完成
        for future in as_completed(futures):
            try:
                result = future.result(timeout=300)
                total_produced += result
                print(f"一个生产者线程完成，生成 {result} 条数据")
            except Exception as e:
                print(f"生产者线程异常: {e}")
    
    print(f"所有生产者完成，共生成 {total_produced} 条数据")

    # 4. 等待原始队列清空，然后通知检验者停止
    print("等待原始队列处理完毕...")
    raw_data_queue.join()
    stop_refiner_event.set()
    
    # 5. 等待检验者完成
    for thread in refiner_threads:
        thread.join(timeout=60)
    print("所有检验者线程已完成")

    # 6. 等待优化队列清空，然后通知消费者停止
    print("等待优化队列处理完毕...")
    refined_data_queue.join()
    
    # 7. 等待消费者完成
    consumer_thread.join(timeout=30)
    
    print(f"处理完成！生产: {total_produced}条 → 检验优化 → 写入文件")
    print(f"输出文件: {output_filename}")




if __name__ == "__main__":
    print("=== 开始三阶段流水线处理 ===")
    main()
