# -*- coding: utf-8 -*-
import gradio as gr
import pandas as pd
import math

def calculate_mortgage(principal, annual_rate, years):
    if principal <= 0:
        return None, None, None, "❌ 貸款總額必須大於 0"
    if annual_rate <= 0:
        return None, None, None, "❌ 年利率必須大於 0"
    if years <= 0:
        return None, None, None, "❌ 貸款年限必須大於 0"
    
    monthly_rate = (annual_rate / 100) / 12
    total_months = int(years * 12)
    
    if monthly_rate == 0:
        monthly_payment = principal / total_months
    else:
        factor = math.pow(1 + monthly_rate, total_months)
        monthly_payment = principal * (monthly_rate * factor) / (factor - 1)
    
    total_payment = monthly_payment * total_months
    total_interest = total_payment - principal
    
    details = []
    remaining_balance = principal
    
    for month in range(1, total_months + 1):
        interest_payment = remaining_balance * monthly_rate
        principal_payment = monthly_payment - interest_payment
        remaining_balance -= principal_payment
        
        if remaining_balance < 0:
            remaining_balance = 0
        
        if month <= 12 or month % 12 == 0 or month == total_months:
            details.append({
                "期數": month,
                "每月還款": f"${monthly_payment:,.0f}",
                "利息": f"${interest_payment:,.0f}",
                "本金": f"${principal_payment:,.0f}",
                "剩餘本金": f"${remaining_balance:,.0f}"
            })
        
        if remaining_balance <= 0:
            break
    
    df_details = pd.DataFrame(details)
    
    return monthly_payment, total_payment, total_interest, df_details


def format_results(monthly_payment, total_payment, total_interest, details_df):
    if monthly_payment is None:
        return details_df
    
    actual_principal = total_payment - total_interest
    interest_ratio = (total_interest / actual_principal) * 100

    result_text = f"""
## 📊 房貸試算結果

---

### 💰 每月還款金額
# **${monthly_payment:,.0f}** / 月

---

### 📈 還款總額與利息
| 項目 | 金額 |
|:---|:---:|
| 貸款總額 | **${actual_principal:,.0f}** |
| 總還款金額 | **${total_payment:,.0f}** |
| 總利息支出 | **${total_interest:,.0f}** |
| 利息佔比 | **{interest_ratio:.1f}%** |

---

### 📅 還款明細表
以下為前12期、每12期及最後一期的還款明細：

{details_df.to_markdown(index=False)}

---

### 📖 公式說明
採用 **本息平均攤還法**，每月還款金額固定，包含本金與利息。

"""

    return result_text


def run_app(principal, rate, years):
    monthly, total, interest, details = calculate_mortgage(principal, rate, years)
    return format_results(monthly, total, interest, details)


# ===== Gradio UI =====
with gr.Blocks() as demo:
    gr.Markdown("# 🏠 房貸試算工具")

    with gr.Row():
        principal = gr.Number(label="貸款金額", value=10000000)
        rate = gr.Number(label="年利率 (%)", value=2.0)
        years = gr.Number(label="貸款年限 (年)", value=30)

    btn = gr.Button("開始計算")
    output = gr.Markdown()

    btn.click(run_app, inputs=[principal, rate, years], outputs=output)

# 啟動
# demo.launch(server_name="0.0.0.0", server_port=8888)
demo.launch(server_name="0.0.0.0", server_port=8888, share=True)
