# 开启“容错保护”：一旦中间哪一步报错（比如数据库没开），立刻停止执行，防止生成空文件
set -e 

cd "$(dirname "$0")"

# 自动获取当前时间（格式：年月日_时分，比如 20260321_1530）
CURRENT_TIME=$(date +%Y%m%d_%H%M)

echo "📦 开始打包【方圆之外】AI 老师傅搬家资料 (版本: ${CURRENT_TIME})..."

# 1. 导出数据库（灵魂）
echo "💾 [1/4] 正在导出最新的聊天账本..."
# 将导出的 sql 文件加上时间戳后缀
docker exec ai_server-postgres-1 pg_dump -c -U postgres fyzb > fyzb_data_${CURRENT_TIME}.sql

# 2. 为正在跑的容器拍快照（生成新镜像）
echo "📸 [2/4] 正在将当前的 Python 环境封存为快照"
docker commit ai_server-fastapi-app-1 ai_server_backup_${CURRENT_TIME}

# 3. 导出刚才 commit 的镜像（躯壳）
echo "📦 [3/4] 正在导出镜像文件 (文件可能达到 1GB，请耐心等待 1-3 分钟)..."
docker save -o ai_server_image_${CURRENT_TIME}.tar ai_server_backup_${CURRENT_TIME}

# 4. 打包代码、配置和 SQL（排除掉没用的碎碎文件）
echo "📚 [4/4] 正在压缩源码和配置..."
zip -r ai_server_package_${CURRENT_TIME}.zip . -x "venv/*" "__pycache__/*" ".git/*" "postgres_data/*" ".DS_Store" "*.tar" "*.zip"

# 5. 打扫战场：把刚才生成的临时 .sql 文件删掉（因为它已经打包进 zip 里了，留着占地方）
rm fyzb_data_${CURRENT_TIME}.sql

echo "------------------------------------------------------------"
echo "✅ 大功告成！钟总，请带走这两个打好标签的最新文件："
echo "1. ai_server_package_${CURRENT_TIME}.zip (包含你的代码、.env 和数据库账本)"
echo "2. ai_server_image_${CURRENT_TIME}.tar   (包含整套 AI 运行环境)"
echo "------------------------------------------------------------"
