# 创建SparkSession
import pyspark
from pyspark.sql import SparkSession
from pyspark.sql import functions as F

# SparkSQL的许多功能封装在SparkSession的方法接口中
spark = SparkSession.builder \
    .appName("test") \
    .config("master", "local[4]") \
    .enableHiveSupport() \
    .getOrCreate()
sc = spark.sparkContext  # 修正这一行

# 读入本地日志文件D:\sousuoci.csv
log_data = spark.read.format('csv').option('sep', '\t').option('header', True).option('encoding', 'utf-8') \
    .schema('time STRING,Area STRING,UserName STRING,gender STRING,Age INT,SearchWord STRING') \
    .load('H:\作业\实验报告\大数据\第3章实训数据\第3章实训数据\sousuoci.csv')

# 查看日志文件模式并查看数据
log_data.printSchema()
log_data.show()

# 探索男女比例：
male_count = log_data.filter(log_data["gender"] == "male").count()
female_count = log_data.filter(log_data["gender"] == "female").count()
total_users = male_count + female_count
male_ratio = male_count / total_users
female_ratio = female_count / total_users
print("男性比例：", male_ratio)
print("女性比例：", female_ratio)

# 年龄分布
age_distribution = log_data.groupBy("Age").count().orderBy("Age")
age_distribution.show()

# 不同地区的人关注的编程技术
city_technology = log_data.groupBy("Area", "SearchWord").count().orderBy("Area", "SearchWord")
city_technology.show()

# 计算用户平均年龄
average_age = log_data.agg(F.mean(log_data['Age'])).show()

# 统计访问网站的用户关注的技术
technology_count = log_data.groupBy("SearchWord").count().orderBy("SearchWord")
print("访问网站的用户关注的技术：")
technology_count.show()

# 统计关注Python的用户及地区
python_users = log_data.filter(log_data["SearchWord"] == "Python").select("UserName", "Area")
print("关注Python的用户及地区：")
python_users.show()

# 统计不同地区的访问用户人数
region_count = log_data.groupBy("Area").count().orderBy("Area")
print("不同地区的访问用户人数：")
region_count.show()
