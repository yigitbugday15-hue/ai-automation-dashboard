from fastapi import APIRouter

router = APIRouter(prefix="/analytics", tags=["analytics"])

@router.get("/stats")
async def get_stats():
    # Mock data - will connect to real DB later
    return {
        "total_messages": 1250,
        "workflows_run": 89,
        "pdfs_processed": 45,
        "leads_generated": 32
    }