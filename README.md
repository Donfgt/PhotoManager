# 照片自动命名打包工具（Photomanager）使用指南

> 集自动推断上课时间、自动给照片命名、自动创建目录结构为一体的功能专一的工具
>
> -HeZ

## 安装

按照提示像普通windows应用一样安装即可，安装时记得勾选创建桌面快捷方式（免得找不到在哪打开）：

![image-20260403162251022](C:\Users\LENOVO\AppData\Roaming\Typora\typora-user-images\image-20260403162251022.png)

安装出来长这样(你先不要管为什么长这样，因为我也不知道用什么图标)：

![image-20260403162756353](C:\Users\LENOVO\AppData\Roaming\Typora\typora-user-images\image-20260403162756353.png)

## 界面介绍

![image-20260403162839750](C:\Users\LENOVO\AppData\Roaming\Typora\typora-user-images\image-20260403162839750.png)

- 创建目录: 用于创建月底需要提交的照片目录，**必须要先预设学校**
- 预设学校: 预设好自己上课的学校以及上课时间（星期几，可多选），然后在创建目录时选择预设学校
- 打开目录列表：打开照片文件夹在本地保存的地方
- 打开包列表：打开已经打包好的照片文件存放在本地的地方
- 目录列表：区域会展示已经创建的照片目录
- 学校列表：区域会展示已经预设好的学校

## 使用方法

### 1.预设学校

点击主界面的“预设学校”，并填好平时上课的学校名，选好上课时间，点击确定即可预设学校:

![image-20260403163209103](C:\Users\LENOVO\AppData\Roaming\Typora\typora-user-images\image-20260403163209103.png)

完成后学校列表会追加一个学校的上课信息：

![image-20260403163246114](C:\Users\LENOVO\AppData\Roaming\Typora\typora-user-images\image-20260403163246114.png)

### 2.创建目录

点击“创建目录”，会弹出如下界面：

![image-20260403163420286](C:\Users\LENOVO\AppData\Roaming\Typora\typora-user-images\image-20260403163420286.png)

填好名字，选好你上课的月份和学校：

![image-20260403163611491](C:\Users\LENOVO\AppData\Roaming\Typora\typora-user-images\image-20260403163611491.png)

#### 自动推算上课日期

注意学校项是紫色的才是选中状态。此时点击“下一步”，程序会根据月份和你在星期几上课**自动推算**在正常情况下（这里的正常情况是指**没有任何其他因素干扰：没有任何调休、假期等可能导致当天无法上课或者调到其他时候上课**的情况下）你的上课日期:

![image-20260403163858129](C:\Users\LENOVO\AppData\Roaming\Typora\typora-user-images\image-20260403163858129.png)

####  据实调整上课日期

根据实际情况，如果哪一天本应该上课却没有上课，则你可以删除这一天。只需把光标**悬置**在日期条目上，对应条目尾部会出现“删除按钮”：

![image-20260403164004768](C:\Users\LENOVO\AppData\Roaming\Typora\typora-user-images\image-20260403164004768.png)

根据实际情况，如果哪一天本不会上课却上了课，则你可以通过“新增日期”添加这一天，单机选中对应日期后点击**“确认”**，亦或者直接**双击**该日期也可添加：

![image-20260403164128042](C:\Users\LENOVO\AppData\Roaming\Typora\typora-user-images\image-20260403164128042.png)

#### 完成创建

最后点击“确认创建”即可创建好所需目录结构（在目录列表中）：

![image-20260403164415625](C:\Users\LENOVO\AppData\Roaming\Typora\typora-user-images\image-20260403164415625.png)

### 3.上传照片

#### 通过“上传”按钮上传照片

将光标悬置在对应日期目录的条目上，会出现“上传”等按钮，点击后即可唤出资源浏览器，选择对应上课日期的照片即可上传：

> 注：上传后照片**自动命名**为正确名称。例如将3张照片上传至“4.2”文件夹，则三张照片分别自动命名为 4.2(1), 4.2(2), 4.2(3)

![image-20260403164544099](C:\Users\LENOVO\AppData\Roaming\Typora\typora-user-images\image-20260403164544099.png)

上传成功后展开目录即可查看名称与缩略图：

![image-20260403164909972](C:\Users\LENOVO\AppData\Roaming\Typora\typora-user-images\image-20260403164909972.png)

#### 通过其他手段上传照片

>  在实际情况中，图片上传的方式很有可能是：手机拍照，传给微信/QQ，然后在电脑登录后批量保存。所以我贴心准备了一些功能来适应这种上传方式。

假设我们是将图片用手机发送给微信，假设是4月2日上课的照片，则先在PhotoManager中复制对应日期的目录路径（点击“复制路径”）：

![image-20260403182436482](C:\Users\LENOVO\AppData\Roaming\Typora\typora-user-images\image-20260403182436482.png)

复制成功会收到提示：

![image-20260403182510694](C:\Users\LENOVO\AppData\Roaming\Typora\typora-user-images\image-20260403182510694.png)

然后进入微信保存图片，在保存图片时将方才复制的路径粘贴替换掉路径栏中原本的路径，然后保存：

![image-20260403182305620](C:\Users\LENOVO\AppData\Roaming\Typora\typora-user-images\image-20260403182305620.png)

![image-20260403182628479](C:\Users\LENOVO\AppData\Roaming\Typora\typora-user-images\image-20260403182628479.png)

![image-20260403182631532](C:\Users\LENOVO\AppData\Roaming\Typora\typora-user-images\image-20260403182631532.png)

保存后，回到软件界面，会发现目录并未变化，此时需要点击“目录列表”按钮旁边的**“刷新”**按钮，刷新目录后变化生效：

![image-20260403184440933](C:\Users\LENOVO\AppData\Roaming\Typora\typora-user-images\image-20260403184440933.png)

此时发现名字没有改变，可以直接点击**“自动命名”**，所有的图片名字就命好了：

![image-20260403184548223](C:\Users\LENOVO\AppData\Roaming\Typora\typora-user-images\image-20260403184548223.png)

继续相同操作直至所有目录图片完成填充。

### 4.打包

光标悬置于**“姓名-日期”目录条目**，相应条目后会出现**“打包”**按钮，点击后会自动将所有子目录压缩成压缩包，压缩包名形式为**“姓名.zip”**，会弹出窗口提示保存路径，若要快速查看压缩包可以点击上方的**“打开包列表”按钮**即可。

![image-20260403185314960](C:\Users\LENOVO\AppData\Roaming\Typora\typora-user-images\image-20260403185314960.png)

![image-20260403185355223](C:\Users\LENOVO\AppData\Roaming\Typora\typora-user-images\image-20260403185355223.png)

![image-20260403185421640](C:\Users\LENOVO\AppData\Roaming\Typora\typora-user-images\image-20260403185421640.png)

安装包解压后的结构为：

```txt
张三/
└──张三/
    ├── 树德实验中学/
    │   ├── 3.5/
    │   │   └── 3.5(1).jpg
    |   |    ...
    │   └── 3.12/
    |   ...
    └── 新都一中/
        └── 3.19/
        ...
```

## 其他功能

### 原始目录列表

如果想查看原始目录，可点击“打开目录列表”按钮：

### 修改学校信息

在**学校列表**的对应学校条目后点击“编辑”按钮即可修改学校名称、上课时间。

![image-20260403191917596](C:\Users\LENOVO\AppData\Roaming\Typora\typora-user-images\image-20260403191917596.png)

### 新增学校

如果在目录创建的时候就漏掉了某些学校，则可以点击姓名目录后的编辑按钮，进入界面添加遗漏的学校（也是在预设学校中选择）：

![image-20260403192056292](C:\Users\LENOVO\AppData\Roaming\Typora\typora-user-images\image-20260403192056292.png)

![image-20260403192108539](C:\Users\LENOVO\AppData\Roaming\Typora\typora-user-images\image-20260403192108539.png)

> 注意：单选，一次只能添加一个

### 新增上课日期

如果在创建目录时遗漏了课时，则可以在对应学校中添加上课日期，只需在学校目录条目后点击“添加”按钮：

![image-20260403192239106](C:\Users\LENOVO\AppData\Roaming\Typora\typora-user-images\image-20260403192239106.png)

### 清空和删除条目

可以在任意目录条目后面删除该目录以及内部的所有子目录，只需点击目录条目后红色的“删除”按钮。

其中日期目录后有“清空”按钮，点击可以清空对应目录中所有图片。