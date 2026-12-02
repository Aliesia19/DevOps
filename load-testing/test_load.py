
from molotov import scenario


@scenario(weight=100)
async def test_home(session):
    async with session.get("http://172.22.224.1:5000/") as response:
        assert response.status == 200

        data = await response.json()
        assert data["status"] == "ok"


@scenario(weight=100)
async def test_health(session):
    async with session.get("http://172.22.224.1:5000/health") as response:
        assert response.status == 200

        data = await response.json()
        assert data["status"] == "healthy"
