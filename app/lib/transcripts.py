import streamlit as st
from .db import get_supabase

def list_recent(limit: int = 3):
    sb = get_supabase()
    user = sb.auth.get_user()
    if not user or not user.user:
        return []
    uid = user.user.id
    try:
        res = (
            sb.table("transcripts")
            .select("id,title,created_at,therapist,patient,summary,file_url")
            .eq("user_id", uid)
            .order("created_at", desc=True)
            .limit(limit)
            .execute()
        )
        return res.data or []
    except Exception:
        return []

def search(keyword: str = "", therapist: str = "", start=None, end=None, page: int = 1, page_size: int = 20):
    sb = get_supabase()
    user = sb.auth.get_user()
    if not user or not user.user:
        return []
    uid = user.user.id
    q = (
        sb.table("transcripts")
        .select("id,title,created_at,therapist,patient,summary,file_url")
        .eq("user_id", uid)
    )
    if keyword:
        q = q.ilike("summary", f"%{keyword}%")
    if therapist:
        q = q.ilike("therapist", f"%{therapist}%")
    if start:
        q = q.gte("created_at", str(start))
    if end:
        q = q.lte("created_at", str(end))
    start_idx = (page - 1) * page_size
    end_idx = page * page_size - 1
    q = q.order("created_at", desc=True).range(start_idx, end_idx)
    try:
        return q.execute().data or []
    except Exception:
        return []
