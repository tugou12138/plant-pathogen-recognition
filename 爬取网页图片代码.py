import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin


def get_all_images(url):
    # 发送请求获取页面内容
    response = requests.get(url)
    if response.status_code != 200:
        print("Failed to retrieve the page.")
        return

    # 使用 BeautifulSoup 解析页面内容
    soup = BeautifulSoup(response.content, 'html.parser')

    # 找到所有的图片标签
    img_tags = soup.find_all('img')

    # 获取每个图片的链接
    image_urls = [urljoin(url, img['src']) for img in img_tags if 'src' in img.attrs]

    return image_urls


def main():
    # 输入目标网址
    target_url = input("请输入目标网址: ")

    # 获取所有图片链接
    image_urls = get_all_images(target_url)

    print(image_urls)
    # 打印图片链接
    print("\n所有图片链接：")
    for img_url in image_urls:
        print(img_url)


if __name__ == "__main__":
    main()
