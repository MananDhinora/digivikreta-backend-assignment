import uvicorn
from fastapi import FastAPI

from app.routes import attendance, members, plans, subscriptions

app = FastAPI(
    title="Service Membership API",
    description="API for managing members, plans, and subscriptions.",
    version="1.0.0",
)

app.include_router(members.router, prefix="/api/members", tags=["Members"])
app.include_router(plans.router, prefix="/api/plans", tags=["Plans"])
app.include_router(
    subscriptions.router, prefix="/api/subscriptions", tags=["Subscriptions"]
)
app.include_router(attendance.router, prefix="/api/attendance", tags=["Attendance"])


@app.get("/", tags=["Root"])
def read_root():
    return {"message": "Hello, world"}


if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
