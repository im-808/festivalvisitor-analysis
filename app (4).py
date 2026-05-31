import streamlit as st
import pandas as pd
import sqlite3
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import os

# 1. 페이지 설정 및 제목
st.set_page_config(page_title="공공데이터 축제 대시보드", layout="wide")
st.title("🎊 전국 지역별 축제 및 방문객 현황")
st.markdown("공공데이터를 활용하여 지역별 축제 수와 방문객 수를 분석합니다.")

# 2. 데이터베이스 연결 확인
DB_FILE = 'festival.db'

if not os.path.exists(DB_FILE):
    st.error(f"🚨 '{DB_FILE}' 파일을 찾을 수 없습니다. 데이터베이스 파일이 같은 폴더에 있는지 확인해주세요!")
    st.stop()

# 3. 데이터 불러오기 (SQL 사용)
def get_data():
    conn = sqlite3.connect(DB_FILE)
    # SQL 문법: 두 테이블을 '지역' 기준으로 합칩니다(JOIN)
    query = """
    SELECT 
        f.지역, 
        f.총축제수, 
        v.총방문객수
    FROM festival_count f
    JOIN visitor_count v ON f.지역 = v.지역
    """
    df = pd.read_sql(query, conn)
    conn.close()
    return df, query

try:
    df, sql_query = get_data()

    # 4. 데이터 정렬 (요청하신 17개 광역자치단체 순서)
    region_order = [
        '서울', '부산', '대구', '인천', '광주', '대전', '울산', '세종', 
        '경기', '강원', '충북', '충남', '전북', '전남', '경북', '경남', '제주'
    ]
    # 데이터에 있는 지역만 순서대로 정렬
    df['지역'] = pd.Categorical(df['지역'], categories=region_order, ordered=True)
    df = df.sort_values('지역')

    # --- 차트 그리기 시작 ---
    st.subheader("📊 지역별 축제 수 및 방문객 수 분석")

    # ① 시각화 (이중 축 콤보 차트)
    fig = make_subplots(specs=[[{"secondary_y": True}]])

    # 막대 차트 (왼쪽 Y축: 축제 수)
    fig.add_trace(
        go.Bar(x=df['지역'], y=df['총축제수'], name="축제 수 (개)", marker_color='skyblue'),
        secondary_y=False,
    )

    # 라인 차트 (오른쪽 Y축: 방문객 수)
    fig.add_trace(
        go.Scatter(x=df['지역'], y=df['총방문객수'], name="방문객 수 (명)", mode='lines+markers', line=dict(color='red', width=3)),
        secondary_y=True,
    )

    # 레이아웃 꾸미기
    fig.update_layout(
        title_text="지역별 축제 현황 (막대: 축제 수, 선: 방문객 수)",
        xaxis_title="지역",
        legend=dict(x=0.01, y=0.99)
    )
    fig.update_yaxes(title_text="<b>축제 수</b> (개)", secondary_y=False)
    fig.update_yaxes(title_text="<b>방문객 수</b> (명)", secondary_y=True)

    st.plotly_chart(fig, use_container_width=True)

    # ② 사용한 SQL 보여주기
    with st.expander("🔍 사용된 SQL 쿼리 보기"):
        st.code(sql_query, language='sql')

    # ③ 인사이트 분석
    st.info("""
    **💡 데이터 인사이트**
    1. 축제 수가 많은 지역이 반드시 방문객 수가 높은 것은 아니며, 특정 지역의 대형 축제가 방문객 집중 현상을 일으킵니다.
    2. 경기도와 서울 지역은 인프라와 접근성 덕분에 축제 수 대비 방문객 효율이 높게 나타납니다.
    3. 지역별 특색을 살린 킬러 콘텐츠 개발이 방문객 유치에 핵심적인 역할을 함을 알 수 있습니다.
    """)

except Exception as e:
    st.error(f"데이터를 처리하는 중 오류가 발생했습니다: {e}")