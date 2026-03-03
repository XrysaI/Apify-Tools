import re
import pandas as pd
import os

# ================= 配置区 =================
INPUT_FILE = "test1.xlsx"  
OUTPUT_FILE = "deduplicated_leads.xlsx"
# ==========================================

def extract_emails(text):
    if not text: return []
    email_pattern = r'[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}'
    # 这里用 set() 做一次单行内的初步去重
    return list(set(re.findall(email_pattern, str(text))))

def run_extraction():
    if not os.path.exists(INPUT_FILE):
        print(f"❌ 找不到文件 {INPUT_FILE}")
        return

    print(f"📖 正在读取文件并进行去重处理...")
    if INPUT_FILE.lower().endswith('.csv'):
        df = pd.read_csv(INPUT_FILE)
    else:
        df = pd.read_excel(INPUT_FILE)

    leads_data = []
    url_cols = [col for col in df.columns if 'url' in col and 'results/' in col]
    num_results = len(url_cols)

    for index, row in df.iterrows():
        current_search_term = row.get('search_term', row.get('keyword', 'Unknown'))
        
        for i in range(num_results):
            url_col = f'results/{i}/url'
            desc_col = f'results/{i}/description'
            title_col = f'results/{i}/title'
            
            if url_col in df.columns:
                url = row.get(url_col, '')
                text_content = f"{row.get(title_col, '')} {row.get(desc_col, '')}"
                
                if pd.isna(url) or url == '':
                    continue
                    
                emails = extract_emails(text_content)
                for email in emails:
                    leads_data.append({
                        "Location": "",
                        "Search Term": current_search_term,
                        "URL": url,
                        "Email address": email.lower() # 统一转为小写，防止大小写造成的重复
                    })

    if leads_data:
        # 1. 转换为原始表格
        output_df = pd.DataFrame(leads_data)
        
        # 2. 【核心步骤】执行去重
        # subset=['Email address'] 表示只要邮箱一样，就视为重复
        # keep='first' 表示保留第一次出现的那个（通常是排名最靠前的搜索结果）
        initial_count = len(output_df)
        output_df.drop_duplicates(subset=['Email address'], keep='first', inplace=True)
        final_count = len(output_df)
        
        # 3. 排序并导出
        output_df = output_df[["Location", "Search Term", "URL", "Email address"]]
        output_df.to_excel(OUTPUT_FILE, index=False)
        
        print("\n" + "="*30)
        print(f"✨ 去重提炼完成！")
        print(f"🧹 原始找到: {initial_count} 个邮箱")
        print(f"✅ 去重后剩余: {final_count} 个唯一邮箱")
        print(f"📂 结果存入: {OUTPUT_FILE}")
        print("="*30)
    else:
        print("\n💡 未发现邮箱。")

if __name__ == "__main__":
    run_extraction()