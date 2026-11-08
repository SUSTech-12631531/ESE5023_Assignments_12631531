# ESE5023_Assignments_12631531


Comments on HW2 from Yali （97/100）

PDF.文件清晰交代了处理思路！（Bouns+2p)

1.1: "死亡数以 Total Deaths 为主、缺失时回退 Deaths" 处理考虑的非常全面（+1p)

1.3: "Ms", "Mw", "Mag", "Mb", "Ml", "Mfa" 几类震级类型定义并不相同，前者缺失时用其他类型值填充可以。
但优先顺序应该合理（Mw → Mag → Ms），Ms在巨震时饱和，所以先用 Mw/Mag 更好。
采用Ms优先漏掉了Japan 2011 本州（Mw 9.1）（-2p）

2. 在剔除缺测（9999 或 -9999）和质控不合格的小时记录时：
df = df[(df["temp_c"] < 999) & (df["temp_c"] > -999)]
df = df[df["qc"].notna()]
这样仍保留了质控代码1，2，5；其中2代表为可疑值，应该剔除。
（1=通过全部；5=通过全部，ASOS/AWOS 来源）
直接通过保留通过质控1.5进行数据筛选更合理。
df = df[df["qc"].isin(["1", "5"])]      （-1p)


3.3 `BASIN` 的取值里有`NA` （North Atlantic），pandas 默认把`NA` 当缺失值,你没有统计NA的数据。（-3p）
3.5 提交的code有报错，plt.show()不会运行，看不到你的台风路径图，但PDF有相关的图。
不扣分，请下次检查代码并保证结果可见。
