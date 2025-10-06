import json, os, queue, threading, random, jsonlines, socket
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from dotenv import load_dotenv
from langchain_openai import ChatOpenAI
from langchain.output_parsers import PydanticOutputParser
from langchain_core.prompts import PromptTemplate
from pydantic import BaseModel, Field

# 数据模型定义
class Factor(BaseModel):
    latex_formula: str = Field(..., description="Latex格式的股市分析因子公式")
    description: str = Field(..., description="因子公式的描述，需介绍逻辑、目的、参数")
    tags: list[str] = Field(..., description="因子的标签分类，如股市分析、公司分析等")

class NoEscapeEncoder(json.JSONEncoder):
    def encode(self, obj):
        if isinstance(obj, str):
            return obj
        else:
            return super().encode(obj)

class FactorGenerator:
    def __init__(self, max_workers=5):
        # 配置参数
        self.BASIC_SUCCESS_TARGET = 10
        self.MUTIL_SUCCESS_TARGET = 20
        self.MAX_ATTEMPTS = 100
        self.MAX_WORKERS = max_workers
        
        # 线程安全控制
        self.write_lock = threading.Lock()
        self.success_count = 0
        self.attempt_count = 0
        
        # 队列系统
        self.raw_data_queue = queue.Queue()
        self.refined_data_queue = queue.Queue()
        
        # 初始化模型
        self._setup_model()
        
        # 初始化提示模板
        self._setup_prompts()
    
    def _setup_model(self):
        """初始化AI模型"""
        load_dotenv()
        api_key = os.getenv("OPENAI_API_KEY")
        api_base = os.getenv("OPENAI_API_BASE")
        
        if not api_key or not api_base:
            raise ValueError("请检查 .env 文件中的 OPENAI_API_KEY 和 OPENAI_API_BASE 配置")
        
        self.model = ChatOpenAI(
            api_key=api_key,
            openai_api_base=api_base,
            model_name="deepseek-r1",
            temperature=0.1
        )
        print("AI模型初始化成功")
    
    def _setup_prompts(self):
        """初始化提示模板"""
        basic_template = """你是一个量化经济分析大师，生成量化分析的因子公式。
要求：
- latex_formula: Latex格式的股市分析因子公式
- description: 因子公式的描述，介绍逻辑、目的、参数
- tags: 因子的标签分类，如股市分析、公司分析等

格式指令：
{format_instructions}
请生成因子公式："""
        
        mutil_template = """根据基础因子{factor}，生成复合因子公式。
要求：
- latex_formula: Latex格式的复合因子公式
- description: 复合因子的描述，介绍组合逻辑、目的
- tags: 因子的标签分类

格式指令：
{format_instructions}
请生成复合因子："""
        
        self.parser = PydanticOutputParser(pydantic_object=Factor)
        
        self.basic_prompt = PromptTemplate(
            template=basic_template,
            input_variables=[],
            partial_variables={"format_instructions": self.parser.get_format_instructions()}
        )
        
        self.mutil_prompt = PromptTemplate(
            template=mutil_template,
            input_variables=["factor"],
            partial_variables={"format_instructions": self.parser.get_format_instructions()}
        )
    
#generate_single_factor
    def random_sample_from_list(self, lines, min_k=4, max_k=8):
        #从列表中随机抽样[3]
        if not lines:
            return []
        k = random.randint(min_k, min(max_k, len(lines)))
        return random.sample(lines, k)
    
    def generate_single_factor(self, prompt_template, factor_data=None, is_basic=True):
        """单个因子生成任务（线程安全）[1,4](@ref)"""
        try:
            if is_basic:
                formatted_prompt = prompt_template.format()
            else:
                # 确保factor_data是字符串格式
                if isinstance(factor_data, list):
                    # 从因子数据中提取描述信息并连接成字符串
                    factor_descriptions = [factor.get('description', '') for factor in factor_data if isinstance(factor, dict)]
                    factor_str = ", ".join(factor_descriptions)
                else:
                    factor_str = str(factor_data) if factor_data else ""
                
                formatted_prompt = prompt_template.format(factor=factor_str)
            
            response = self.model.invoke(formatted_prompt)
            raw_output = response.content.strip()
            
            # 解析输出
            parsed_data = self.parser.parse(raw_output)
            return parsed_data
            
        except Exception as e:
            print(f"因子生成失败: {str(e)}")
            return None
    
    def basic_factor_worker(self, worker_id):
        """基础因子生成工作线程[1](@ref)"""
        print(f"基础因子工作线程 {worker_id} 启动")
        
        while self.success_count < self.BASIC_SUCCESS_TARGET and self.attempt_count < self.MAX_ATTEMPTS:
            with threading.Lock():
                self.attempt_count += 1
                current_attempt = self.attempt_count
            
            try:
                # 传入正确的prompt_template
                factor_data = self.generate_single_factor(
                    prompt_template=self.basic_prompt, 
                    is_basic=True
                )
                
                if factor_data:
                    with self.write_lock:
                        self.success_count += 1
                        
                        # 写入JSONL文件[4](@ref)
                        with open("basic_factors.jsonl", "a", encoding="utf-8") as f:
                            json_str = json.dumps(
                                factor_data.model_dump(),
                                cls=NoEscapeEncoder,
                                ensure_ascii=False
                            )
                            f.write(json_str + "\n")
                    
                    print(f"线程{worker_id} 成功生成基础因子 {self.success_count}/{self.BASIC_SUCCESS_TARGET}")
                    
            except Exception as e:
                print(f"线程{worker_id} 第{current_attempt}次尝试失败: {e}")
    
    def mutil_factor_worker(self, basic_factors, worker_id):
        """复合因子生成工作线程[8](@ref)"""
        print(f"复合因子工作线程 {worker_id} 启动")
        local_success_count = 0
        
        for i, basic_factor in enumerate(basic_factors):
            if local_success_count >= self.MUTIL_SUCCESS_TARGET // self.MAX_WORKERS:
                break
                
            try:
                # 使用基础因子组合生成复合因子
                factor_combination = self.random_sample_from_list(basic_factors, 2, 4)
                if len(factor_combination) < 2:
                    continue
                
                # 传入正确的参数：prompt_template和factor_data
                mutil_factor = self.generate_single_factor(
                    prompt_template=self.mutil_prompt,
                    factor_data=factor_combination,  # 传入因子数据
                    is_basic=False
                )
                
                if mutil_factor:
                    with self.write_lock:
                        # 写入JSONL文件[4](@ref)
                        with open("mutil_factors.jsonl", "a", encoding="utf-8") as f:
                            json_str = json.dumps(
                                mutil_factor.model_dump(),
                                cls=NoEscapeEncoder,
                                ensure_ascii=False
                            )
                            f.write(json_str + "\n")
                    
                    local_success_count += 1
                    print(f"线程{worker_id} 生成复合因子 {local_success_count}")
                    
            except Exception as e:
                print(f"线程{worker_id} 处理因子失败: {e}")
    
    def load_basic_factors(self):
        """加载已生成的基础因子[4](@ref)"""
        basic_factors = []
        if os.path.exists("basic_factors.jsonl"):
            with open("basic_factors.jsonl", "r", encoding="utf-8") as f:
                for line in f:
                    if line.strip():
                        try:
                            factor_data = json.loads(line)
                            basic_factors.append(factor_data)
                        except json.JSONDecodeError as e:
                            print(f"解析基础因子行失败: {e}")
        
        print(f"加载到 {len(basic_factors)} 个基础因子")
        print(f"basic_factors 类型: {type(basic_factors)}") #--------------------------------------------------------调试信息
        return basic_factors
    
    def generate_basic_factors(self):
        #多线程生成基础因子[1,5]
        print("开始多线程生成基础因子...")
        
        # 重置计数器
        self.success_count = 0
        self.attempt_count = 0
        
        # 清空或创建输出文件
        with open("basic_factors.jsonl", "w", encoding="utf-8") as f:
            f.write("")
        
        # 使用线程池执行任务[1](@ref)
        with ThreadPoolExecutor(max_workers=self.MAX_WORKERS) as executor:
            futures = [
                executor.submit(self.basic_factor_worker, i) 
                for i in range(self.MAX_WORKERS)
            ]
            
            # 等待所有任务完成或达到目标
            for future in futures:
                try:
                    future.result(timeout=300)  # 5分钟超时
                except Exception as e:
                    print(f"线程执行异常: {e}")
        
        print(f"基础因子生成完成，成功生成 {self.success_count} 个因子")
    
    def generate_mutil_factors(self):
        """多线程生成复合因子[8](@ref)"""
        print("开始多线程生成复合因子...")
        
        # 加载基础因子
        basic_factors = self.load_basic_factors()
        if not basic_factors:
            print("未找到基础因子，请先运行基础因子生成")
            return
        
        # 清空或创建输出文件
        with open("mutil_factors.jsonl", "w", encoding="utf-8") as f:
            f.write("")
        
        # 使用线程池执行任务[5](@ref)
        with ThreadPoolExecutor(max_workers=self.MAX_WORKERS) as executor:
            # 将基础因子分配给不同工作线程
            factor_chunks = self._chunk_factors(basic_factors, self.MAX_WORKERS)
            
            futures = [
                executor.submit(self.mutil_factor_worker, chunk, i) 
                for i, chunk in enumerate(factor_chunks)
            ]
            
            for future in futures:
                try:
                    future.result(timeout=300)
                except Exception as e:
                    print(f"复合因子线程异常: {e}")
        
        print("复合因子生成完成")
    
    def _chunk_factors(self, factors, n_chunks):
        #将因子列表分块用于多线程处理[1]
        chunk_size = max(1, len(factors) // n_chunks)
        return [factors[i:i + chunk_size] for i in range(0, len(factors), chunk_size)]
    
    def run_full_pipeline(self):
        """运行完整的因子生成管道
        if not self._check_network() or not self._test_api_connection():
            print("网络或API连接异常，无法继续")
            return"""
        
        print("=" * 50)
        print("开始因子生成管道")
        print("=" * 50)
        
        # 阶段1: 生成基础因子
        print("\n阶段1: 生成基础因子")
        self.generate_basic_factors()
        
        # 阶段2: 生成复合因子
        print("\n阶段2: 生成复合因子")
        self.generate_mutil_factors()
        
        print("\n" + "=" * 50)
        print("因子生成管道执行完成")
        print("=" * 50)
        
        # 统计结果
        basic_count = self._count_lines("basic_factors.jsonl")
        mutil_count = self._count_lines("mutil_factors.jsonl")
        
        print(f"生成统计:")
        print(f"- 基础因子: {basic_count} 个")
        print(f"- 复合因子: {mutil_count} 个")
    
    def _count_lines(self, filename):
        """统计文件行数"""
        if os.path.exists(filename):
            with open(filename, "r", encoding="utf-8") as f:
                return sum(1 for line in f if line.strip())
        return 0

# 使用示例
if __name__ == "__main__":
    # 创建因子生成器实例
    factor_generator = FactorGenerator(max_workers=5)
    
    # 运行完整管道
    factor_generator.run_full_pipeline()

    #format