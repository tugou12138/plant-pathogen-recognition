/*
    *global console
    *FileName:chat.js
    *PATH:static/js
    *Time: 2023/7/30 14:51
    *Author: zzy
*/


document.addEventListener("DOMContentLoaded", () => {
    // 定位初始化ai助理的消息
    const toastInit = document.querySelector("#toastInit")
    popupToast()

    // 定位发送按钮
    const sendBtn = document.querySelector("#send")
    // 定位toast存放容器
    const toastContainer = document.querySelector("#toastContainer")


    function gen_params(appid, question) {
        // 生成请求体
        const data = {
            header: {
                app_id: appid,
                uid: "1234",
            },
            parameter: {
                chat: {
                    domain: "4.0Ultra",
                    random_threshold: 0.5,
                    max_tokens: 2048,
                    auditing: "default",
                },
            },
            payload: {
                message: {
                    text: [
                        {role: "user", content: question},
                    ],
                },
            },
        };
        return data;
    }

    const insertToast = (type, content = '') => {
        /**
         * @param {string} type - 传递一个类别, 可以是user风格或者是assistant风格
         * @param {string} [content] - 传递一个文本内容, 会被传递到user风格toastDOM消息内
         * @return {undefined} void
         */
            // 插入一条吐司对话框
            // 构造插入内容
        const toastUser = `<div class="row user p-2">
            <div class="col-12">
                <div class="toast show offset-xxl-7 offset-xl-7 offset-lg-6 offset-md-5 offset-sm-2 offset-1 animate__animated animate__zoomInUp" 
                role="alert" aria-live="assertive"
                     aria-atomic="true" id="toastPlacement">
                    <div class="toast-header rounded-3">
                        <svg class="bd-placeholder-img rounded me-2" width="20" height="20"
                             xmlns="http://www.w3.org/2000/svg"
                             aria-hidden="true" preserveAspectRatio="xMidYMid slice" focusable="false">
                            <rect width="100%" height="100%" fill="pink"></rect>
                        </svg>
                        <strong class="me-auto">User</strong>
                        <small class="text-muted">${new Date().toLocaleTimeString([], {
                hour: '2-digit',
                minute: '2-digit',
                second: '2-digit'
            })}</small>
                        <button type="button" class="btn-close" data-bs-dismiss="toast" aria-label="Close"></button>
                    </div>
                    <div class="toast-body">
                        ${content}
                    </div>
                </div>
            </div>
        </div>`

        const toastAssistant = `
        <div class="row assistant p-2">
            <div class="col-12">
                <div class="toast show animate__animated animate__fadeInBottomRight animate__delay-1s animate" role="alert" aria-live="assertive"
                     aria-atomic="true" id="toastPlacement">
                    <div class="toast-header rounded-3">
                        <svg class="bd-placeholder-img rounded me-2" width="20" height="20"
                             xmlns="http://www.w3.org/2000/svg"
                             aria-hidden="true" preserveAspectRatio="xMidYMid slice" focusable="false">
                            <rect width="100%" height="100%" fill="#007aff"></rect>
                        </svg>
                        <strong class="me-auto">讯飞星火</strong>
                        <small class="text-muted">${new Date().toLocaleTimeString([], {
            hour: '2-digit',
            minute: '2-digit',
            second: '2-digit'
        })}</small>
                        <button type="button" class="btn-close" data-bs-dismiss="toast" aria-label="Close"></button>
                    </div>
                    <div class="toast-body">

                    </div>
                </div>
            </div>
        </div>
        `

        if (type === 'user') {
            // 插入到容器中
            toastContainer.innerHTML += toastUser
        } else if (type === "assistant") {
            toastContainer.innerHTML += toastAssistant
        } else {
            console.log('type参数错误: ', type)
        }

    }


    // 入口程序, 触发会话, 参数是问题
    const main = (question) => {
        // 创建一个ai消息容器等待接收消息
        insertToast('assistant')


        let newToast = document.querySelector(".assistant:last-child");
        // 配置选项中设置 childList 为 true, 检测新的子节点
        const config = {childList: true};
        // 开始监听子容器的高度变化
        observer.observe(newToast, config);


        // 执行生成链接的方法
        axios.get("/spark_url").then((response) => {
            const wsUrl = response.data.ws_url
            const appid = response.data.appid
            // 创建一个websocket对象
            const socket = new WebSocket(wsUrl);

            // 监听连接事件
            socket.onopen = () => {
                console.log("WebSocket连接已建立");
                console.log(JSON.stringify(gen_params(appid, question)))
                socket.send(JSON.stringify(gen_params(appid, question))); // 替换为您自己的app ID和问题
            };

            // 监听信息
            socket.onmessage = (event) => {
                // 当收到消息时触发此回调
                const response = JSON.parse(event.data);
                console.log("接收到消息: ", response.payload.choices.text[0].content);
                let toastList = document.querySelectorAll(".toast-body")
                let toastLength = toastList.length
                if (response.payload && response.payload.usage) {
                    // 如果消息含有usage字段, 则表示此消息为最后一条信息

                    // 写入最后一句话
                    const content = response.payload.choices.text[0].content.trim();
                    toastList[toastLength - 1].innerText += content
                    // 会话结束，关闭WebSocket连接
                    socket.close();
                    console.log("与星火的会话结束", new Date().toLocaleTimeString());
                } else {
                    // 如果不是最后一条消息, 则一直接收并追加
                    const content = response.payload.choices.text[0].content.trim();
                    // 写入内容
                    toastList[toastLength - 1].innerText += content

                    console.log(content, "发送了消息", new Date().toLocaleTimeString());
                }
            };

            socket.onclose = () => {
                console.log("WebSocket连接已关闭");
            };

            socket.onerror = (error) => {
                console.error("WebSocket发生错误: ", error);
            };

        }).catch((error) => {
            console.error("生成WebSocket URL出错: ", error);
        });
    }

    sendBtn.addEventListener("click", () => {
        // 当点击发送按钮后, 收集文本框输入文本
        const textArea = document.querySelector("#user-question")
        let msg = textArea.value.trim()
        console.log(msg)
        //生成用户消息对话框
        insertToast('user', msg)
        // 跟踪最新生成的目标容器
        const lastUserToast = document.querySelector(".user:last-child")
        lastUserToast.scrollIntoView({behavior: 'smooth'})

        // todo: 由于网络速度很快所以暂不建立loading动画

        // 执行连接
        main(msg)

    })


    // const toastBodyContainer = document.querySelector("#toastContainer");

    // 监听子容器的高度变化
    const observer = new ResizeObserver(function (entries) {
        entries.forEach((value, index) => {
            console.log(value.contentRect.height)
        })
        console.log("触发监控")
        // 更新滚动位置
        toastContainer.scrollTop = toastContainer.scrollHeight;
        console.log("scrollTop:", toastContainer.scrollTop)
        console.log("scrollHeight:", toastContainer.scrollHeight)
    });

})

