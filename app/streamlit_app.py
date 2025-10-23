"""Streamlit front-end for the document assistant agent."""
from __future__ import annotations

from pathlib import Path
from typing import Any, Dict

import streamlit as st

from agent.graph import build_graph
from agent.state import AgentArtifacts


def _default_question() -> str:
    repo_root = Path(__file__).resolve().parents[1]
    readme_path = repo_root / "README.md"
    question = ""
    if readme_path.exists():
        text = readme_path.read_text(encoding="utf-8")
        marker = "① 삼성전자를 지원한 이유"
        if marker in text:
            start = text.index(marker)
            question = text[start : start + 120]
    return question


def run_graph(payload: Dict[str, Any]) -> AgentArtifacts:
    graph = build_graph()
    result = graph.invoke(payload)
    artifacts: AgentArtifacts = result.get("artifacts")  # type: ignore[assignment]
    if artifacts is None:
        artifacts = AgentArtifacts()
    return artifacts


st.set_page_config(layout="wide", page_title="SCSA 문서 작성 도우미")
st.title("SCSA 문서 작성 도우미")

with st.sidebar:
    st.header("문항 설정")
    question = st.text_area("지원 문항", value=_default_question(), height=160)
    company = st.text_input("회사/전형", value="Samsung SCSA DX")
    tone = st.selectbox("희망 톤", ["담백", "열정", "분석적", "차분"])
    run_button = st.button("생성하기", type="primary")

materials = st.text_area(
    "경험/프로젝트 노트",
    value="""- 6개월 간 LangChain 기반 사내 문서봇 개발\n- FastAPI + Vertex AI로 사내 질의응답 서비스 운영\n- GPU 없이 비동기 처리 최적화 경험""",
    height=220,
)

job_context = {"company": company, "tone": tone}

if run_button:
    with st.spinner("에이전트가 문항을 분석하는 중입니다..."):
        artifacts = run_graph(
            {
                "question": question,
                "materials": materials,
                "job_context": job_context,
            }
        )
    st.subheader("최종 결과")
    st.write(artifacts.final or "(결과가 생성되지 않았습니다)")

    if artifacts.review_report:
        st.markdown("### 품질 리포트")
        report = artifacts.review_report
        st.json(
            {
                "ai_like_score": report.ai_like_score,
                "fit_score": report.fit_score,
                "duplicate_rate": report.duplicate_rate,
                "notes": report.notes,
            }
        )

    st.markdown("### 초안")
    st.write(artifacts.draft or "(초안이 생성되지 않았습니다)")

    st.markdown("### 구조화된 경험")
    data = [exp.__dict__ for exp in artifacts.structured_experiences]
    st.json(data)
else:
    st.info("사이드바에서 문항과 경험을 입력한 뒤 ‘생성하기’를 눌러주세요.")
