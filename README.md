# 县招办考生报名管理系统

Vue 3 + FastAPI + SQLite 全栈应用，解决县招办单机版表格登记效率低下、照片人工审核排队问题。

## 快速启动

```bash
docker-compose up --build
```

- 前端：http://localhost
- 后端 API：http://localhost:8000
- OpenAPI 文档：http://localhost:8000/docs

## 本地开发

```bash
# 后端
cd backend
pip install -r requirements.txt
uvicorn main:app --reload --port 8000

# 前端
cd frontend
npm install
npm run dev
```

## ER 图

```
┌──────────────────────┐       ┌──────────────────────────┐
│       batches        │       │       candidates         │
├──────────────────────┤       ├──────────────────────────┤
│ id          PK INT   │◄──┐   │ id             PK INT    │
│ name        VARCHAR  │   │   │ exam_number    VARCHAR   │
│ exam_date   VARCHAR  │   │   │ name           VARCHAR   │
│ exam_center VARCHAR  │   └───│ batch_id       FK INT    │
│ payment_status VARCHAR│      │ subject_combo  VARCHAR   │
│ photo_review_status  │      │ residency      VARCHAR   │
│ created_at  DATETIME │      │ photo_filename VARCHAR   │
│ deleted_at  DATETIME │      │ deleted_at     DATETIME  │
└──────────────────────┘       └──────────────────────────┘
```

## 接口清单

### 系统

| 方法 | 路径 | 说明 |
|------|------|------|
| GET | `/api/health` | 健康检查 |

### 考生档案

| 方法 | 路径 | 说明 |
|------|------|------|
| GET | `/api/candidates/combos` | 获取合法选科组合列表 |
| GET | `/api/candidates` | 分页检索考生（支持 batch_id / subject_combo / keyword 筛选） |
| GET | `/api/candidates/{id}` | 获取考生详情 |
| POST | `/api/candidates` | 创建考生（选科组合不合法时拒绝保存） |
| PUT | `/api/candidates/{id}` | 更新考生 |
| DELETE | `/api/candidates/{id}` | 软删除考生（设置 deleted_at） |

### 报名批次

| 方法 | 路径 | 说明 |
|------|------|------|
| GET | `/api/batches` | 分页检索批次（支持 payment_status / photo_review_status 筛选） |
| GET | `/api/batches/{id}` | 获取批次详情 |
| POST | `/api/batches` | 创建批次 |
| PUT | `/api/batches/{id}` | 更新批次 |
| DELETE | `/api/batches/{id}` | 软删除批次 |

### 证件照上传

| 方法 | 路径 | 说明 |
|------|------|------|
| POST | `/api/photos/upload/{candidate_id}` | 上传证件照（校验分辨率≥413×626、文件≤200KB、背景色近似白） |

## 业务规则

- **选科组合**：3+1+2 模式，语数外为必考，首选（物理/历史）× 再选2门（化学/生物/政治/地理），共 12 种合法组合，非法组合拒绝保存
- **证件照校验**：分辨率 ≥ 413×626、文件大小 ≤ 200KB、背景色近似白（RGB 各通道 ≥ 200，采样边缘像素判定）
- **软删除**：删除操作仅设置 `deleted_at` 时间戳，不物理删除记录
- **附件存储**：照片文件存储在本地 `uploads/` 目录

## 技术栈

| 层 | 技术 |
|----|------|
| 前端 | Vue 3 + Element Plus + Vue Router + Axios |
| 后端 | FastAPI + SQLAlchemy + Pydantic v2 + Pillow |
| 数据库 | SQLite |
| 部署 | Docker Compose（前端 Nginx + 后端 Uvicorn） |
