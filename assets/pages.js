/* NomadCeuticals site header: the one top bar on every page (home, OTC finder, API docs, 404).
   Source of truth: scripts/site_header.js + scripts/site_header.css, inlined into each page by scripts/site_header.py.
   To add or change a menu item, edit NAV below (and its label in i18n/ui.json), then rebuild: every page picks it up.

   NCHeader.render({ base, active, lang, t, onLang })
     base   where the home page is, relative to this page: "" (the home page itself), "./", "../" or "/"
     active which item is current: "prov", "med", "otc", "learn", "help" or "" (home)
     lang   interface language; t(key) translates (defaults to the labels built in from i18n/ui.json)
     onLang called when the visitor picks a language (the home page re-renders itself; other pages just relabel the bar) */
const NCHeader = (() => {
  const C = {"logo":"<svg xmlns=\"http://www.w3.org/2000/svg\" viewBox=\"211 190 962 180\" aria-hidden=\"true\" focusable=\"false\" xmlns:c2pa=\"http://c2pa.org/manifest\"><path d=\"M364.20 264.83A65 65 0 0 0 293.64 215.42\" fill=\"none\" stroke=\"#92171A\" stroke-width=\"10\"/><path d=\"M285.83 216.80A65 65 0 0 0 236.42 287.36\" fill=\"none\" stroke=\"#92171A\" stroke-width=\"10\"/><path d=\"M237.80 295.17A65 65 0 0 0 308.36 344.58\" fill=\"none\" stroke=\"#92171A\" stroke-width=\"10\"/><path d=\"M316.17 343.20A65 65 0 0 0 365.58 272.64\" fill=\"none\" stroke=\"#92171A\" stroke-width=\"10\"/><path d=\"M389.00 280.00L361.00 291.00L361.00 269.00Z\" fill=\"#92171A\"/><path d=\"M301.00 192.00L312.00 220.00L290.00 220.00Z\" fill=\"#92171A\"/><path d=\"M213.00 280.00L241.00 269.00L241.00 291.00Z\" fill=\"#92171A\"/><path d=\"M301.00 368.00L290.00 340.00L312.00 340.00Z\" fill=\"#92171A\"/><rect x=\"247\" y=\"261.5\" width=\"108\" height=\"37.0\" rx=\"5\" fill=\"#92171A\"/><rect x=\"282.5\" y=\"226\" width=\"37.0\" height=\"108\" rx=\"5\" fill=\"#92171A\"/><path d=\"M417.138 310.1V249.90000000000003H428.662L464.18 293.244H458.59V249.90000000000003H472.35V310.1H460.912L425.308 266.75600000000003H430.898V310.1ZM515.866 311.132Q508.728 311.132 502.66499999999996 308.81Q496.602 306.488 492.173 302.274Q487.744 298.06 485.293 292.384Q482.842 286.708 482.842 280.0Q482.842 273.29200000000003 485.293 267.61600000000004Q487.744 261.94000000000005 492.216 257.72600000000006Q496.688 253.51200000000003 502.70799999999997 251.19000000000003Q508.728 248.86800000000002 515.78 248.86800000000002Q522.918 248.86800000000002 528.895 251.19000000000003Q534.872 253.51200000000003 539.3009999999999 257.72600000000006Q543.73 261.94000000000005 546.2239999999999 267.57300000000004Q548.718 273.206 548.718 280.0Q548.718 286.708 546.2239999999999 292.427Q543.73 298.146 539.3009999999999 302.317Q534.872 306.488 528.895 308.81Q522.918 311.132 515.866 311.132ZM515.78 299.264Q519.822 299.264 523.219 297.88800000000003Q526.616 296.512 529.1959999999999 293.932Q531.776 291.35200000000003 533.1949999999999 287.826Q534.614 284.3 534.614 280.0Q534.614 275.70000000000005 533.1949999999999 272.17400000000004Q531.776 268.648 529.239 266.06800000000004Q526.702 263.48800000000006 523.262 262.1120000000001Q519.822 260.73600000000005 515.78 260.73600000000005Q511.738 260.73600000000005 508.341 262.1120000000001Q504.944 263.48800000000006 502.36400000000003 266.06800000000004Q499.784 268.648 498.365 272.17400000000004Q496.946 275.70000000000005 496.946 280.0Q496.946 284.214 498.365 287.783Q499.784 291.35200000000003 502.321 293.932Q504.858 296.512 508.298 297.88800000000003Q511.738 299.264 515.78 299.264ZM559.21 310.1V249.90000000000003H570.734L596.362 292.384H590.256L615.454 249.90000000000003H626.892L627.064 310.1H613.992L613.906 269.93800000000005H616.314L596.19 303.73600000000005H589.912L569.358 269.93800000000005H572.282V310.1ZM633.428 310.1 660.26 249.90000000000003H674.02L700.938 310.1H686.318L664.302 256.952H669.806L647.704 310.1ZM646.844 297.20000000000005 650.542 286.622H681.502L685.286 297.20000000000005ZM707.216 310.1V249.90000000000003H734.564Q744.3679999999999 249.90000000000003 751.8499999999999 253.64100000000002Q759.332 257.382 763.546 264.09000000000003Q767.76 270.798 767.76 280.0Q767.76 289.11600000000004 763.546 295.8670000000001Q759.332 302.61800000000005 751.8499999999999 306.35900000000004Q744.3679999999999 310.1 734.564 310.1ZM721.148 298.66200000000003H733.876Q739.896 298.66200000000003 744.325 296.38300000000004Q748.754 294.10400000000004 751.2049999999999 289.89000000000004Q753.656 285.67600000000004 753.656 280.0Q753.656 274.23800000000006 751.2049999999999 270.067Q748.754 265.896 744.325 263.617Q739.896 261.338 733.876 261.338H721.148Z\" fill=\"#3A3A3A\"/><path d=\"M809.062 310.61600000000004Q802.268 310.61600000000004 796.5060000000001 308.33700000000005Q790.744 306.05800000000005 786.53 301.93000000000006Q782.316 297.802 779.951 292.212Q777.586 286.622 777.586 280.0Q777.586 273.37800000000004 779.951 267.788Q782.316 262.19800000000004 786.5730000000001 258.07000000000005Q790.83 253.94200000000004 796.5920000000001 251.663Q802.354 249.38400000000001 809.148 249.38400000000001Q815.684 249.38400000000001 821.446 251.57700000000003Q827.2080000000001 253.77000000000004 831.164 258.156L827.1220000000001 262.19800000000004Q823.424 258.41400000000004 818.952 256.737Q814.48 255.06000000000003 809.32 255.06000000000003Q803.902 255.06000000000003 799.258 256.90900000000005Q794.614 258.75800000000004 791.174 262.15500000000003Q787.734 265.552 785.799 270.067Q783.864 274.582 783.864 280.0Q783.864 285.418 785.799 289.933Q787.734 294.44800000000004 791.174 297.845Q794.614 301.242 799.258 303.091Q803.902 304.94 809.32 304.94Q814.48 304.94 818.952 303.22Q823.424 301.5 827.1220000000001 297.716L831.164 301.75800000000004Q827.2080000000001 306.144 821.446 308.38Q815.684 310.61600000000004 809.062 310.61600000000004ZM862.64 310.53000000000003Q855.588 310.53000000000003 850.256 307.563Q844.924 304.596 841.914 299.39300000000003Q838.904 294.19 838.904 287.482Q838.904 280.774 841.785 275.61400000000003Q844.6659999999999 270.454 849.6969999999999 267.487Q854.728 264.52000000000004 861.006 264.52000000000004Q867.37 264.52000000000004 872.315 267.40100000000007Q877.26 270.28200000000004 880.098 275.485Q882.9359999999999 280.68800000000005 882.9359999999999 287.482Q882.9359999999999 287.91200000000003 882.893 288.385Q882.85 288.858 882.85 289.374H843.548V284.81600000000003H879.582L877.174 286.622Q877.174 281.72 875.067 277.89300000000003Q872.96 274.06600000000003 869.348 271.91600000000005Q865.736 269.766 861.006 269.766Q856.362 269.766 852.664 271.91600000000005Q848.966 274.06600000000003 846.902 277.93600000000004Q844.838 281.80600000000004 844.838 286.79400000000004V287.74Q844.838 292.90000000000003 847.117 296.813Q849.396 300.726 853.481 302.919Q857.566 305.112 862.812 305.112Q866.9399999999999 305.112 870.509 303.65000000000003Q874.078 302.18800000000005 876.658 299.178L880.098 303.134Q877.088 306.74600000000004 872.573 308.63800000000003Q868.058 310.53000000000003 862.64 310.53000000000003ZM914.068 310.53000000000003Q908.3059999999999 310.53000000000003 904.0059999999999 308.38Q899.7059999999999 306.23 897.3409999999999 301.93Q894.9759999999999 297.63 894.9759999999999 291.18V264.95000000000005H901.082V290.492Q901.082 297.716 904.651 301.371Q908.2199999999999 305.026 914.67 305.026Q919.4 305.026 922.883 303.091Q926.366 301.156 928.2149999999999 297.458Q930.064 293.76000000000005 930.064 288.6V264.95000000000005H936.17V310.1H930.3219999999999V297.716L931.2679999999999 299.952Q929.1179999999999 304.94 924.603 307.735Q920.088 310.53000000000003 914.068 310.53000000000003ZM967.4739999999999 310.53000000000003Q961.11 310.53000000000003 957.6700000000001 307.09000000000003Q954.23 303.65000000000003 954.23 297.372V254.97400000000002H960.336V297.028Q960.336 300.98400000000004 962.357 303.134Q964.3779999999999 305.28400000000005 968.1619999999999 305.28400000000005Q972.204 305.28400000000005 974.87 302.96200000000005L977.02 307.348Q975.2139999999999 308.982 972.6769999999999 309.75600000000003Q970.14 310.53000000000003 967.4739999999999 310.53000000000003ZM946.146 270.024V264.95000000000005H974.096V270.024ZM988.1139999999999 310.1V264.95000000000005H994.2199999999999V310.1ZM991.2099999999998 254.97400000000002Q989.3179999999999 254.97400000000002 988.0279999999998 253.68400000000003Q986.7379999999998 252.39400000000003 986.7379999999998 250.58800000000002Q986.7379999999998 248.78200000000004 988.0279999999998 247.53500000000003Q989.3179999999999 246.288 991.2099999999998 246.288Q993.1019999999999 246.288 994.3919999999998 247.49200000000002Q995.6819999999999 248.69600000000003 995.6819999999999 250.50200000000004Q995.6819999999999 252.39400000000003 994.435 253.68400000000003Q993.1879999999999 254.97400000000002 991.2099999999998 254.97400000000002ZM1029.9959999999999 310.53000000000003Q1023.2879999999999 310.53000000000003 1017.9989999999999 307.563Q1012.7099999999999 304.596 1009.6999999999999 299.39300000000003Q1006.6899999999999 294.19 1006.6899999999999 287.482Q1006.6899999999999 280.68800000000005 1009.6999999999999 275.528Q1012.7099999999999 270.36800000000005 1017.9989999999999 267.4440000000001Q1023.2879999999999 264.52000000000004 1029.9959999999999 264.52000000000004Q1035.7579999999998 264.52000000000004 1040.4019999999998 266.75600000000003Q1045.0459999999998 268.992 1047.712 273.46400000000006L1043.154 276.56Q1040.8319999999999 273.12 1037.3919999999998 271.486Q1033.952 269.85200000000003 1029.9099999999999 269.85200000000003Q1025.0939999999998 269.85200000000003 1021.2239999999999 272.0450000000001Q1017.3539999999999 274.23800000000006 1015.1179999999999 278.1940000000001Q1012.882 282.15000000000003 1012.882 287.482Q1012.882 292.814 1015.1179999999999 296.77Q1017.3539999999999 300.726 1021.2239999999999 302.919Q1025.0939999999998 305.112 1029.9099999999999 305.112Q1033.952 305.112 1037.3919999999998 303.47800000000007Q1040.8319999999999 301.84400000000005 1043.154 298.49L1047.712 301.586Q1045.0459999999998 305.97200000000004 1040.4019999999998 308.25100000000003Q1035.7579999999998 310.53000000000003 1029.9959999999999 310.53000000000003ZM1087.9599999999998 310.1V300.124L1087.7019999999998 298.49V281.80600000000004Q1087.7019999999998 276.04400000000004 1084.4769999999999 272.94800000000004Q1081.2519999999997 269.85200000000003 1074.888 269.85200000000003Q1070.5019999999997 269.85200000000003 1066.5459999999998 271.314Q1062.59 272.776 1059.8379999999997 275.184L1057.0859999999998 270.62600000000003Q1060.5259999999998 267.702 1065.3419999999999 266.111Q1070.158 264.52000000000004 1075.4899999999998 264.52000000000004Q1084.2619999999997 264.52000000000004 1089.0349999999999 268.86300000000006Q1093.8079999999998 273.206 1093.8079999999998 282.064V310.1ZM1072.3939999999998 310.53000000000003Q1067.3199999999997 310.53000000000003 1063.5789999999997 308.85300000000007Q1059.8379999999997 307.17600000000004 1057.8599999999997 304.20900000000006Q1055.8819999999998 301.242 1055.8819999999998 297.372Q1055.8819999999998 293.846 1057.5589999999997 290.96500000000003Q1059.2359999999999 288.084 1063.0629999999999 286.321Q1066.8899999999999 284.55800000000005 1073.34 284.55800000000005H1088.9059999999997V289.11600000000004H1073.5119999999997Q1066.9759999999999 289.11600000000004 1064.4389999999999 291.43800000000005Q1061.9019999999998 293.76000000000005 1061.9019999999998 297.20000000000005Q1061.9019999999998 301.07000000000005 1064.9119999999998 303.39200000000005Q1067.9219999999998 305.714 1073.34 305.714Q1078.4999999999998 305.714 1082.2409999999998 303.34900000000005Q1085.9819999999997 300.98400000000004 1087.7019999999998 296.512L1089.0779999999997 300.726Q1087.3579999999997 305.19800000000004 1083.1009999999997 307.86400000000003Q1078.8439999999998 310.53000000000003 1072.3939999999998 310.53000000000003ZM1110.4059999999997 310.1V246.288H1116.5119999999997V310.1ZM1145.666 310.53000000000003Q1140.0759999999998 310.53000000000003 1135.0879999999997 308.939Q1130.1 307.348 1127.262 304.94L1130.014 300.124Q1132.7659999999998 302.18800000000005 1137.0659999999998 303.69300000000004Q1141.3659999999998 305.19800000000004 1146.0959999999998 305.19800000000004Q1152.5459999999998 305.19800000000004 1155.3839999999998 303.177Q1158.2219999999998 301.156 1158.2219999999998 297.802Q1158.2219999999998 295.30800000000005 1156.6309999999999 293.889Q1155.0399999999997 292.47 1152.4599999999998 291.73900000000003Q1149.8799999999999 291.00800000000004 1146.6979999999999 290.492Q1143.5159999999998 289.976 1140.377 289.288Q1137.2379999999998 288.6 1134.658 287.26700000000005Q1132.0779999999997 285.934 1130.4869999999996 283.612Q1128.8959999999997 281.29 1128.8959999999997 277.42Q1128.8959999999997 273.72200000000004 1130.9599999999998 270.798Q1133.024 267.874 1137.023 266.197Q1141.022 264.52000000000004 1146.7839999999999 264.52000000000004Q1151.1699999999998 264.52000000000004 1155.5559999999998 265.68100000000004Q1159.9419999999998 266.84200000000004 1162.7799999999997 268.73400000000004L1160.1139999999998 273.636Q1157.1039999999998 271.572 1153.6639999999998 270.669Q1150.224 269.766 1146.7839999999999 269.766Q1140.6779999999999 269.766 1137.797 271.87300000000005Q1134.916 273.98 1134.916 277.24800000000005Q1134.916 279.82800000000003 1136.5069999999998 281.29Q1138.0979999999997 282.752 1140.7209999999998 283.569Q1143.3439999999998 284.386 1146.4829999999997 284.90200000000004Q1149.6219999999998 285.418 1152.761 286.149Q1155.8999999999999 286.88 1158.5229999999997 288.127Q1161.1459999999997 289.374 1162.7369999999996 291.653Q1164.3279999999997 293.932 1164.3279999999997 297.63Q1164.3279999999997 301.586 1162.1349999999998 304.467Q1159.9419999999998 307.348 1155.7709999999997 308.939Q1151.6 310.53000000000003 1145.666 310.53000000000003Z\" fill=\"#3A3A3A\"/><\/svg>","counts":{"medicines":124,"providers":725},"langs":[["en","English"],["zh-Hans","简体中文"],["zh-Hant","繁體中文"],["es","Español"],["pt","Português"],["th","ไทย"]],"labels":{"navHome":{"en":"Home","zh-Hans":"首页","zh-Hant":"首頁","es":"Inicio","pt":"Início","th":"หน้าแรก"},"navMedicines":{"en":"Medicines","zh-Hans":"药物","zh-Hant":"藥物","es":"Medicamentos","pt":"Medicamentos","th":"ยา"},"navProviders":{"en":"Clinics","zh-Hans":"诊所","zh-Hant":"診所","es":"Clínicas","pt":"Clínicas","th":"คลินิก"},"navOtc":{"en":"Pharmacy","zh-Hans":"药店常用药","zh-Hant":"藥局常用藥","es":"Farmacia","pt":"Farmácia","th":"ร้านขายยา"},"navLearn":{"en":"Learn","zh-Hans":"了解","zh-Hant":"了解","es":"Aprende","pt":"Aprender","th":"เรียนรู้"},"navHelp":{"en":"Help now","zh-Hans":"紧急求助","zh-Hant":"緊急求助","es":"Ayuda urgente","pt":"Ajuda urgente","th":"ขอความช่วยเหลือ"},"language":{"en":"Language","zh-Hans":"语言","zh-Hant":"語言","es":"Idioma","pt":"Idioma","th":"ภาษา"},"textSize":{"en":"Text size","zh-Hans":"字号","zh-Hant":"字級","es":"Tamaño del texto","pt":"Tamanho do texto","th":"ขนาดตัวอักษร"},"tsDefault":{"en":"Default","zh-Hans":"默认","zh-Hant":"預設","es":"Normal","pt":"Normal","th":"ปกติ"},"tsLarge":{"en":"Large","zh-Hans":"大","zh-Hant":"大","es":"Grande","pt":"Grande","th":"ใหญ่"},"tsLarger":{"en":"Extra large","zh-Hans":"特大","zh-Hant":"特大","es":"Muy grande","pt":"Muito grande","th":"ใหญ่มาก"}},"icons":{"stethoscope":"<path d=\"M11 2v2\"/><path d=\"M5 2v2\"/><path d=\"M5 3H4a2 2 0 0 0-2 2v4a6 6 0 0 0 12 0V5a2 2 0 0 0-2-2h-1\"/><path d=\"M8 15a6 6 0 0 0 12 0v-3\"/><circle cx=\"20\" cy=\"10\" r=\"2\"/>","pill":"<path d=\"m10.5 20.5 10-10a4.95 4.95 0 1 0-7-7l-10 10a4.95 4.95 0 1 0 7 7\"/><path d=\"m8.5 8.5 7 7\"/>","store":"<path d=\"M15 21v-5a1 1 0 0 0-1-1h-4a1 1 0 0 0-1 1v5\"/><path d=\"M17.774 10.31a1.12 1.12 0 0 0-1.549 0 2.5 2.5 0 0 1-3.451 0 1.12 1.12 0 0 0-1.548 0 2.5 2.5 0 0 1-3.452 0 1.12 1.12 0 0 0-1.549 0 2.5 2.5 0 0 1-3.77-3.248l2.889-4.184A2 2 0 0 1 7 2h10a2 2 0 0 1 1.653.873l2.895 4.192a2.5 2.5 0 0 1-3.774 3.244\"/><path d=\"M4 10.95V19a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2v-8.05\"/>","book-open":"<path d=\"M12 5v16\"/><path d=\"M20.001 19A2 2 0 0 0 22 17V5a2 2 0 0 0-1.999-2L16 3.002A5 5 0 0 0 12 5a5 5 0 0 0-4-2H4a2 2 0 0 0-2 2v12a2 2 0 0 0 1.999 2H8a5 5 0 0 1 4 2 5 5 0 0 1 4-2z\"/>","life-buoy":"<circle cx=\"12\" cy=\"12\" r=\"10\"/><path d=\"m4.93 4.93 4.24 4.24\"/><path d=\"m14.83 9.17 4.24-4.24\"/><path d=\"m14.83 14.83 4.24 4.24\"/><path d=\"m9.17 14.83-4.24 4.24\"/><circle cx=\"12\" cy=\"12\" r=\"4\"/>"}};
  const NAV = [
    { id: "prov", key: "navProviders", hash: "#providers", icon: "stethoscope" },
    { id: "med", key: "navMedicines", hash: "#medicines", icon: "pill" },
    { id: "otc", key: "navOtc", page: "otc-finder.html", icon: "store" },
    { id: "learn", key: "navLearn", page: "learn.html", icon: "book-open" },
  ];
  const HELP = { id: "help", key: "navHelp", hash: "#help", icon: "life-buoy" };
  const icon = n => `<svg class="hi" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">${C.icons[n] || ""}</svg>`;
  const TS = [["tsDefault", 1], ["tsLarge", 1.15], ["tsLarger", 1.3]];
  const SHORT = { en: "EN", "zh-Hans": "简", "zh-Hant": "繁", es: "ES", pt: "PT", th: "TH" };  // compact language button on phones
  const ICON_TS = '<svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="10.5" cy="10.5" r="6.5" fill="none" stroke="currentColor" stroke-width="2"/><path d="M15.5 15.5 21 21" stroke="currentColor" stroke-width="2.4" stroke-linecap="round"/><path d="M7.6 12.6 10.5 7.4l2.9 5.2M8.5 11h4" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/></svg>';
  const ICON_GLOBE = '<svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="9" fill="none" stroke="currentColor" stroke-width="1.8"/><path d="M3 12h18M12 3c2.5 2.6 3.7 5.6 3.7 9s-1.2 6.4-3.7 9c-2.5-2.6-3.7-5.6-3.7-9S9.5 5.6 12 3z" fill="none" stroke="currentColor" stroke-width="1.8"/></svg>';
  const store = { get(k) { try { return localStorage.getItem(k); } catch (e) { return null; } }, set(k, v) { try { localStorage.setItem(k, v); } catch (e) {} } };
  const esc = s => String(s).replace(/[&<>"']/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));

  function pickLang() {
    const ok = l => C.langs.some(x => x[0] === l);
    const q = new URLSearchParams(location.search).get("lang");
    if (ok(q)) return q;
    const s = store.get("pf-lang");
    if (ok(s)) return s;
    for (const n of (navigator.languages || [navigator.language || "en"])) {
      const l = String(n).toLowerCase();
      if (/^zh-(tw|hk|mo|hant)/.test(l)) return "zh-Hant";
      if (l.startsWith("zh")) return "zh-Hans";
      for (const c of ["es", "pt", "th", "en"]) if (l.startsWith(c)) return c;
    }
    return "en";
  }

  const applyTs = v => document.documentElement.style.setProperty("--ts", v);
  applyTs(TS.some(x => String(x[1]) === store.get("nc-ts")) ? store.get("nc-ts") : 1);

  let opts = { base: "", active: "", lang: "en" };
  const label = k => { const e = C.labels[k] || {}; return e[opts.lang] || e.en || k; };
  const href = item => opts.base === ""
    ? (item.hash || item.page)                   // home page: in-page routes, sibling pages
    : opts.base + (item.hash || item.page);     // other pages: back to the home page / sibling

  function render(o) {
    opts = Object.assign(opts, o || {});
    const t = opts.t || label;
    const el = document.getElementById("sitebar");
    if (!el) return "";
    const cur = getComputedStyle(document.documentElement).getPropertyValue("--ts").trim() || "1";
    el.innerHTML = `<div class="topbar">
    <a class="brand" href="${opts.base === "" ? "#" : opts.base}" aria-label="NomadCeuticals: ${esc(t("navHome"))}">${C.logo}</a>
    <div class="topbar-end">
    <nav class="nav" aria-label="Sections">
      ${NAV.map(i => `<a href="${href(i)}"${opts.active === i.id ? ' aria-current="page"' : ""}>${icon(i.icon)}<span>${esc(t(i.key))}</span></a>`).join("\n      ")}
    </nav>
    <a class="helpbtn" href="${href(HELP)}"${opts.active === "help" ? ' aria-current="page"' : ""}>${icon(HELP.icon)}<span>${esc(t(HELP.key))}</span></a>
    <div class="tsel"><button type="button" class="tsbtn" id="tsbtn" aria-haspopup="true" aria-expanded="false" aria-controls="tsmenu" aria-label="${esc(t("textSize"))}" title="${esc(t("textSize"))}">${ICON_TS}</button>
      <div class="tsmenu" id="tsmenu" role="group" aria-label="${esc(t("textSize"))}" hidden>
        ${TS.map(([k, v], i) => `<button type="button" data-ts="${v}" aria-pressed="${String(v) === cur}"><span class="tsA" style="font-size:${16 + i * 4}px" aria-hidden="true">A</span>${esc(t(k))}</button>`).join("")}
      </div></div>
    <label class="langsel"><span class="sr">${esc(t("language"))}</span>${ICON_GLOBE}<span class="lcode" aria-hidden="true">${esc(SHORT[opts.lang] || opts.lang)}</span>
      <select id="lang" aria-label="${esc(t("language"))}">${C.langs.map(([c, n]) => `<option value="${c}" ${c === opts.lang ? "selected" : ""}>${n}</option>`).join("")}</select>
    </label>
    </div>
  </div>`;
    return "";
  }

  document.addEventListener("click", e => {
    const btn = e.target.closest("#tsbtn"), menu = document.getElementById("tsmenu"), pick = e.target.closest("#tsmenu [data-ts]");
    if (pick) {
      applyTs(pick.dataset.ts); store.set("nc-ts", pick.dataset.ts);
      menu.querySelectorAll("[data-ts]").forEach(b => b.setAttribute("aria-pressed", String(b === pick)));
      return;
    }
    if (btn) { const open = menu.hidden; menu.hidden = !open; btn.setAttribute("aria-expanded", String(open)); if (open) menu.querySelector('[aria-pressed="true"]')?.focus(); return; }
    if (menu && !menu.hidden && !e.target.closest(".tsel")) { menu.hidden = true; document.getElementById("tsbtn").setAttribute("aria-expanded", "false"); }
  });
  document.addEventListener("keydown", e => {
    const menu = document.getElementById("tsmenu");
    if (e.key === "Escape" && menu && !menu.hidden) { menu.hidden = true; const b = document.getElementById("tsbtn"); b.setAttribute("aria-expanded", "false"); b.focus(); }
  });
  document.addEventListener("change", e => {
    if (!e.target || e.target.id !== "lang") return;
    const l = e.target.value;
    if (opts.onLang) return opts.onLang(l);
    store.set("pf-lang", l);
    render({ lang: l });
  });

  return { render, pickLang, store, langs: C.langs };
})();

/*nc-report-form*/
(function () {
  var S = {"en": ["Report a problem", "Tell us what's wrong or out of date and we'll check it.", "What kind of problem?", ["Wrong or out-of-date information", "Closed, moved or no longer offers this", "Something on the site doesn't work", "Suggestion", "Something else"], "What's wrong?", "For example: the phone number has changed, or they no longer offer PrEP.", "Your email (optional)", "Only if you'd like a reply.", "Send report", "Cancel", "Sending…", "Thank you. We've received your report and will check it.", "Sorry, the report couldn't be sent. Please try again later.", "About", "Please don't include personal health details."], "zh-Hans": ["报告问题", "告诉我们哪里有误或已过时，我们会核实。", "问题类型", ["信息有误或已过时", "已关闭、已搬迁或不再提供此服务", "网站功能有问题", "建议", "其他"], "哪里有问题？", "例如：电话号码已更改，或不再提供 PrEP。", "您的电子邮箱（选填）", "如需回复请填写。", "发送报告", "取消", "正在发送…", "谢谢！我们已收到您的报告，会尽快核实。", "抱歉，报告未能发送，请稍后再试。", "关于", "请不要填写个人健康信息。"], "zh-Hant": ["回報問題", "告訴我們哪裡有誤或已過時，我們會核實。", "問題類型", ["資訊有誤或已過時", "已關閉、已搬遷或不再提供此服務", "網站功能有問題", "建議", "其他"], "哪裡有問題？", "例如：電話號碼已更改，或不再提供 PrEP。", "您的電子郵件（選填）", "如需回覆請填寫。", "送出回報", "取消", "正在送出…", "謝謝！我們已收到您的回報，會盡快核實。", "抱歉，回報未能送出，請稍後再試。", "關於", "請不要填寫個人健康資訊。"], "es": ["Informar de un problema", "Cuéntanos qué está mal o desactualizado y lo revisaremos.", "¿Qué tipo de problema?", ["Información incorrecta o desactualizada", "Cerrado, se mudó o ya no ofrece esto", "Algo del sitio no funciona", "Sugerencia", "Otra cosa"], "¿Qué está mal?", "Por ejemplo: el teléfono ha cambiado o ya no ofrecen PrEP.", "Tu correo (opcional)", "Solo si quieres una respuesta.", "Enviar", "Cancelar", "Enviando…", "Gracias. Hemos recibido tu informe y lo revisaremos.", "No se pudo enviar el informe. Inténtalo de nuevo más tarde.", "Sobre", "No incluyas datos personales de salud."], "pt": ["Comunicar um problema", "Diga-nos o que está errado ou desatualizado e vamos verificar.", "Que tipo de problema?", ["Informação errada ou desatualizada", "Fechou, mudou de morada ou já não oferece isto", "Algo no site não funciona", "Sugestão", "Outro"], "O que está errado?", "Por exemplo: o telefone mudou ou já não oferecem PrEP.", "O seu email (opcional)", "Só se quiser uma resposta.", "Enviar", "Cancelar", "A enviar…", "Obrigado. Recebemos a sua comunicação e vamos verificar.", "Não foi possível enviar. Tente novamente mais tarde.", "Sobre", "Não inclua dados pessoais de saúde."], "th": ["แจ้งปัญหา", "บอกเราว่าข้อมูลใดผิดหรือล้าสมัย แล้วเราจะตรวจสอบ", "ประเภทของปัญหา", ["ข้อมูลผิดหรือล้าสมัย", "ปิดแล้ว ย้ายแล้ว หรือไม่มีบริการนี้แล้ว", "บางอย่างในเว็บไซต์ใช้งานไม่ได้", "ข้อเสนอแนะ", "อื่น ๆ"], "มีอะไรผิด", "เช่น เบอร์โทรเปลี่ยนแล้ว หรือไม่มีบริการ PrEP แล้ว", "อีเมลของคุณ (ไม่บังคับ)", "กรอกเฉพาะเมื่อต้องการให้เราตอบกลับ", "ส่งรายงาน", "ยกเลิก", "กำลังส่ง…", "ขอบคุณ เราได้รับรายงานของคุณแล้วและจะตรวจสอบ", "ขออภัย ส่งรายงานไม่สำเร็จ โปรดลองอีกครั้งภายหลัง", "เกี่ยวกับ", "โปรดอย่าใส่ข้อมูลสุขภาพส่วนตัว"]}, CATS = ["wrong_info", "closed", "site_bug", "suggestion", "other"];
  function L() { var l = document.documentElement.lang || "en"; return S[l] || S[l.split("-")[0]] || S.en; }
  function esc(s) { return String(s == null ? "" : s).replace(/[&<>"]/g, function (c) { return {"&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;"}[c]; }); }
  window.ncReport = function (ctx) {
    ctx = ctx || {};
    var s = L(), d = document.getElementById("nc-report");
    if (!d) { d = document.createElement("dialog"); d.id = "nc-report"; document.body.appendChild(d); }
    d.setAttribute("aria-labelledby", "nc-report-title");
    d.innerHTML = '<form method="dialog" novalidate>' +
      '<h2 id="nc-report-title">' + esc(s[0]) + '</h2><p>' + esc(s[1]) + '</p>' +
      (ctx.about ? '<p class="nc-about">' + esc(s[13]) + ': ' + esc(ctx.about) + '</p>' : '') +
      '<label>' + esc(s[2]) + '<select name="category">' + s[3].map(function (c, i) { return '<option value="' + CATS[i] + '">' + esc(c) + '</option>'; }).join("") + '</select></label>' +
      '<label>' + esc(s[4]) + ' <small>' + esc(s[5]) + '</small><textarea name="details" required maxlength="4000"></textarea></label>' +
      '<p class="nc-warn">' + esc(s[14]) + '</p>' +
      '<label>' + esc(s[6]) + ' <small>' + esc(s[7]) + '</small><input type="email" name="email" autocomplete="email" maxlength="200"></label>' +
      '<label class="nc-hp" aria-hidden="true">Website<input type="text" name="website" tabindex="-1" autocomplete="off"></label>' +
      '<div class="nc-msg" role="status" hidden></div>' +
      '<div class="nc-row"><button type="button" class="nc-cancel">' + esc(s[9]) + '</button><button type="submit" class="nc-send">' + esc(s[8]) + '</button></div></form>';
    var f = d.querySelector("form"), msg = d.querySelector(".nc-msg"), send = d.querySelector(".nc-send"), cancel = d.querySelector(".nc-cancel");
    cancel.onclick = function () { d.close(); };
    f.onsubmit = function (e) {
      e.preventDefault();
      if (!f.details.value.trim()) { f.details.focus(); return; }
      if (f.email.value && !f.email.checkValidity()) { f.email.focus(); return; }
      send.disabled = true; send.textContent = s[10];
      var body = { category: f.category.value, details: f.details.value.trim(), email: f.email.value.trim(), website: f.website.value,
                   about: ctx.about || "", record_id: ctx.id || "", page: location.href, lang: document.documentElement.lang || "" };
      fetch("/report.php", { method: "POST", headers: { "Content-Type": "application/json", "Accept": "application/json" }, body: JSON.stringify(body) })
        .then(function (r) { return r.json().catch(function () { return {}; }).then(function (j) { if (!r.ok || !j.ok) throw new Error(j.error || r.status); }); })
        .then(function () {
          msg.hidden = false; msg.className = "nc-msg nc-ok"; msg.textContent = s[11];
          f.querySelectorAll("label, .nc-warn, .nc-about, p:not(.nc-msg)").forEach(function (el) { el.hidden = true; el.style.display = "none"; });
          send.hidden = true; cancel.textContent = "OK"; cancel.focus();
        })
        .catch(function () { msg.hidden = false; msg.className = "nc-msg nc-err"; msg.textContent = s[12]; send.disabled = false; send.textContent = s[8]; });
    };
    d.showModal();
    f.details.focus();
    return false;
  };
})();
