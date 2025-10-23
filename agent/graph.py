"""LangGraph-based orchestration for the document assistant agent."""
from __future__ import annotations

import json
from typing import Any, Dict, List

from langchain_openai import ChatOpenAI
from langgraph.graph import END, StateGraph

from .prompts import draft_prompt, experience_prompt, review_prompt, rubric_prompt
from .state import AgentArtifacts, ReviewReport, Rubric, StructuredExperience


def _safe_json_loads(raw: str) -> Any:
    try:
        return json.loads(raw)
    except json.JSONDecodeError as exc:
        raise ValueError(f"Failed to parse JSON from LLM response: {raw}") from exc


def build_graph(model: str = "gpt-4o-mini", temperature: float = 0.2) -> Any:
    llm = ChatOpenAI(model=model, temperature=temperature)
    graph: StateGraph = StateGraph(dict)

    def analyze_node(state: Dict[str, Any]) -> Dict[str, Any]:
        prompt = rubric_prompt()
        messages = prompt.format_messages(
            question=state["question"], job_context=state.get("job_context", {})
        )
        response = llm.invoke(messages)
        data = _safe_json_loads(response.content)
        rubric = Rubric(
            competencies=data.get("competencies", []),
            tone=data.get("tone", ""),
            must_include=data.get("must_include", []),
            avoid=data.get("avoid", []),
            length_limit=data.get("length_limit"),
            structure_hint=data.get("structure_hint"),
        )
        artifacts: AgentArtifacts = state.get("artifacts", AgentArtifacts())
        artifacts.rubric = rubric
        state["artifacts"] = artifacts
        return state

    def structure_node(state: Dict[str, Any]) -> Dict[str, Any]:
        artifacts: AgentArtifacts = state.get("artifacts", AgentArtifacts())
        rubric = artifacts.rubric
        if rubric is None:
            raise RuntimeError("Rubric must be computed before structuring experiences.")
        prompt = experience_prompt()
        messages = prompt.format_messages(
            competencies=", ".join(rubric.competencies),
            tone=rubric.tone,
            experiences=state.get("materials", ""),
        )
        response = llm.invoke(messages)
        data = _safe_json_loads(response.content)
        experiences: List[StructuredExperience] = []
        if isinstance(data, list):
            for item in data:
                if not isinstance(item, dict):
                    continue
                experiences.append(
                    StructuredExperience(
                        title=str(item.get("title", "")),
                        summary=str(item.get("summary", "")),
                        relevance_score=float(item.get("relevance_score", 0.0)),
                        highlights=[str(b) for b in item.get("highlights", []) if isinstance(b, str)],
                    )
                )
        artifacts.structured_experiences = experiences
        state["artifacts"] = artifacts
        return state

    def draft_node(state: Dict[str, Any]) -> Dict[str, Any]:
        artifacts: AgentArtifacts = state.get("artifacts", AgentArtifacts())
        rubric = artifacts.rubric
        if rubric is None:
            raise RuntimeError("Rubric must be available before drafting.")
        highlights: List[str] = []
        for exp in artifacts.structured_experiences:
            highlights.append(f"[{exp.title}] {exp.summary}")
            highlights.extend(f"- {bullet}" for bullet in exp.highlights)
        prompt = draft_prompt()
        messages = prompt.format_messages(
            question=state["question"],
            tone=rubric.tone,
            must_include=", ".join(rubric.must_include),
            avoid=", ".join(rubric.avoid),
            structure_hint=", ".join(rubric.structure_hint or []),
            length_limit=rubric.length_limit or "제한 없음",
            highlights="\n".join(highlights) or "(제공된 경험이 없습니다)",
        )
        response = llm.invoke(messages)
        artifacts.draft = response.content.strip()
        state["artifacts"] = artifacts
        return state

    def review_node(state: Dict[str, Any]) -> Dict[str, Any]:
        artifacts: AgentArtifacts = state.get("artifacts", AgentArtifacts())
        rubric = artifacts.rubric
        draft = artifacts.draft
        if rubric is None or draft is None:
            raise RuntimeError("Draft and rubric must be prepared before review.")
        prompt = review_prompt()
        messages = prompt.format_messages(rubric=rubric.__dict__, draft=draft)
        response = llm.invoke(messages)
        data = _safe_json_loads(response.content)
        artifacts.final = data.get("revised", draft)
        artifacts.review_report = ReviewReport(
            ai_like_score=float(data.get("ai_like_score", 0.0)),
            fit_score=float(data.get("fit_score", 0.0)),
            duplicate_rate=str(data.get("duplicate_rate", "unknown")),
            notes=data.get("notes", ""),
        )
        state["artifacts"] = artifacts
        return state

    graph.add_node("analyze", analyze_node)
    graph.add_node("structure", structure_node)
    graph.add_node("draft", draft_node)
    graph.add_node("review", review_node)

    graph.set_entry_point("analyze")
    graph.add_edge("analyze", "structure")
    graph.add_edge("structure", "draft")
    graph.add_edge("draft", "review")
    graph.add_edge("review", END)

    return graph.compile()
