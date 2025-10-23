"""Prompt templates for the document assistant agent."""
from __future__ import annotations

from langchain.prompts import ChatPromptTemplate


def rubric_prompt() -> ChatPromptTemplate:
    return ChatPromptTemplate.from_messages(
        [
            (
                "system",
                "You analyze job application questions and extract evaluation rubrics. "
                "Return a compact JSON with keys competencies, tone, must_include, avoid, "
                "length_limit, structure_hint. length_limit should be an integer if present.",
            ),
            (
                "user",
                "Question:\n{question}\n\nJob context:\n{job_context}\n",
            ),
        ]
    )


def experience_prompt() -> ChatPromptTemplate:
    return ChatPromptTemplate.from_messages(
        [
            (
                "system",
                "You convert raw experience notes into structured highlights that match a rubric. "
                "Return JSON list of objects with title, summary, relevance_score (0-1 float), "
                "and highlights (list of short bullet strings).",
            ),
            (
                "user",
                "Rubric competencies: {competencies}\nTone: {tone}\nExperiences:\n{experiences}\n",
            ),
        ]
    )


def draft_prompt() -> ChatPromptTemplate:
    return ChatPromptTemplate.from_messages(
        [
            (
                "system",
                "You draft job application essays. Follow the structure hints and stay within the "
                "length limit. Avoid AI clichés and keep a natural Korean tone.",
            ),
            (
                "user",
                "Question: {question}\nTone: {tone}\nMust include: {must_include}\n"
                "Avoid: {avoid}\nStructure hint: {structure_hint}\n"
                "Length limit: {length_limit}\nAvailable highlights:\n{highlights}\n",
            ),
        ]
    )


def review_prompt() -> ChatPromptTemplate:
    return ChatPromptTemplate.from_messages(
        [
            (
                "system",
                "You are a precise editor. Improve the draft so it fits the rubric, removes "
                "repetition, and keeps a human tone. Provide JSON with revised, ai_like_score (0-1), "
                "fit_score (0-1), duplicate_rate (low/medium/high), and notes.",
            ),
            (
                "user",
                "Rubric: {rubric}\nDraft:\n{draft}\n",
            ),
        ]
    )
