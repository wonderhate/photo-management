# 共享 UI 差异分类清单

本清单由当前工作树生成，比较 `frontend/src` 与 `web/frontend/src` 同名文件的原始字节 SHA-256。两端能力文案已同步后，当前基线以实际结果为准。

- `frontend/src` 文件数：365
- `web/frontend/src` 文件数：377
- 同名文件：365
- root-only 文件：0
- web-only 文件：12
- 原始字节差异：167

## 分类定义

| 结论 | 含义 |
| --- | --- |
| 保留 | 数据或模型清单先保持双份，只校验契约。 |
| 收敛 | 纯 UI、文案或领域契约分批收敛。 |
| 适配 | 共享调用契约，运行时由 adapter 保持差异。 |
| 独占 | 平台、文件系统、worker 或网络边界保持独立。 |

## 统计

- 保留：4
- 收敛：92
- 适配：30
- 独占：41

## 当前同名差异文件（167 个）

| 相对路径 | frontend SHA-256 | web SHA-256 | M0 结论 | 差异原因 |
| --- | --- | --- | --- | --- |
| `AIStudio.tsx` | `74d23c87df7f5ae388bd36b8d318a92b67c38d71c35e66f7bcdafe1b039eb9f7` | `0afba10eb0953ef85399d395b94e25d425da1ed27ec579edae931f7fa5891639` | 收敛 | 界面结构、文案或纯领域契约适合分批收敛 |
| `AlbumsPage.tsx` | `f1808abee7ea6adf9ca07956dfe253c7f27ed2c3baa655445df4b22d792fd827` | `16ef73872f2afc72a919af4d6cd030067dfc8ca90f3464b164d02e55ef0ebd88` | 收敛 | 界面结构、文案或纯领域契约适合分批收敛 |
| `AnalysisPages.tsx` | `2a6f98d06b5cad0356938fff113990881b0362af6c95e3c4fc5bca0a0b423fcc` | `00dcee0c0c1bb66154dc04f99fa643eaf8b791a46a4a1b27c355dc3400761efb` | 收敛 | 界面结构、文案或纯领域契约适合分批收敛 |
| `App.tsx` | `e4c51e23dea6261ed83fcafd9187207c76a25f8232fb466400e793537da2db39` | `ec045c53f23fc42e1f748d9fd2c58e7b4de46befee9d635c3e07d4576b929d12` | 收敛 | 界面结构、文案或纯领域契约适合分批收敛 |
| `BatchEditDialog.tsx` | `500c3f2f3cd8402fe30e5e5b3309f27c8056e578252ef33d5b239730d8c6d951` | `8174045c74a51be8ca77ac66d66d96dc6ad0c8b47676009cb2ebd78a7872b78e` | 收敛 | 界面结构、文案或纯领域契约适合分批收敛 |
| `ComparePage.tsx` | `030e20d51ee6e9d3f15e2e2447b991145edbea69bfa5cb2f95c12dc03cb0276e` | `bda4fae6744e65eab55cb94210f7fc63df598dcdd63a63f826387e9cebdfc6e7` | 收敛 | 界面结构、文案或纯领域契约适合分批收敛 |
| `FaceGroupDecisions.tsx` | `46542ad332f77672adec194c7702ae5c2363503995bad616d5a765bae8807be8` | `296f6d72c6b31fa4c1e614b49b3b82e09e45b8a719c53c56ec65e3e4871335cb` | 收敛 | 界面结构、文案或纯领域契约适合分批收敛 |
| `FacesPage.tsx` | `f8a868fa402de150f12aa2cf92773ca1aa96dc93c12573f174762136f280dbee` | `a1a75a06de1f0e02d84a242f7748f88f51acbd9f44bdd43376685142abce05c7` | 收敛 | 界面结构、文案或纯领域契约适合分批收敛 |
| `FilmTrain.tsx` | `6199424fe373304f815214b841e51365149d602cffb44e3dd8ac7782bf1949df` | `b6d8b4d0f67f2e080353ed08f8f4116745debcd685df72918f8f8baf6aa0f696` | 收敛 | 界面结构、文案或纯领域契约适合分批收敛 |
| `RatingColorLabel.tsx` | `3461efc97007a26a43e2cf4a3fe51db2d0a261543715ad83a2aa9cd204bbc556` | `f5c858718e584fd8d271f5f7d68b11472d1eb799eff833e4be78254711ab0d84` | 收敛 | 界面结构、文案或纯领域契约适合分批收敛 |
| `RuleAlbumDialog.tsx` | `9bc2e7f3a59a350a3f376b59526c564fc2ae70cd408a6c96a98f9ea2c702cb9a` | `d71ec5085b1ec2bebee1db35b212f7ae5ee1a60133c643912b631553de921ab4` | 收敛 | 界面结构、文案或纯领域契约适合分批收敛 |
| `SettingsPage.tsx` | `0b6a5a13a62edbd89da23f6e1d57931afc23cfa23c344def71c153c2e06a49c2` | `7d0cc1f15ac2691b34e708228dd3db0d56668f4e4b4c5c895a6e6973bd52afde` | 收敛 | 界面结构、文案或纯领域契约适合分批收敛 |
| `TimelinePage.tsx` | `9dd7c4be617b8226524075957002c16234ab5ec40f46a8e7cb8ca7536a27e689` | `3ef88cee3e4bfb10c231b089eef832138c89fd00dce139da10eb73504a2a14ac` | 收敛 | 界面结构、文案或纯领域契约适合分批收敛 |
| `WatermarkExportDialog.tsx` | `dc972abfb66212ca3a7b998bbcc80cef24d6b69dec293fb0a64c6bd51b51d17f` | `39820163674706afe5e02d62123eab7922bc2230b55a8fb7c5580c4235f831a3` | 收敛 | 界面结构、文案或纯领域契约适合分批收敛 |
| `WatermarkGalleryPage.tsx` | `dcafd12e9a69e842dd06c7d7613284fac3b9f568d9f10a573418965869b9e095` | `658f6b1f4856c3c54865eab037c6a756599b4241199a011e1ceb774d19d43adc` | 收敛 | 界面结构、文案或纯领域契约适合分批收敛 |
| `WatermarkPage.tsx` | `21955be164bfbdbb7a56e511f09bbdb8a7db5fa8def1d15603164b48a95e0a77` | `561281792d516c7d450222a4c2e467bd263c6728b97c771fe207213260ddb683` | 收敛 | 界面结构、文案或纯领域契约适合分批收敛 |
| `ai-studio.css` | `6a58e3f15f3b91dd561cada83c3a1b95604170a3a9c47ce301091b2cd3ccca3f` | `cc62a0d72bf6d71ed24122f15ef6b26c89b92f504309cf9877fdf6b29f8ec735` | 收敛 | 界面结构、文案或纯领域契约适合分批收敛 |
| `api.ts` | `07182798ac483468b4a3c2f06dbe288a89febaceec984fb05850ba8f43409af9` | `a7b50597610e223f187e9fd1958ab3446c0456c112f9c1c2d13a136b78aa7285` | 适配 | 共享接口和交互契约，运行时差异通过 adapter 保持 |
| `archive.css` | `bfc7d517ee3e3a44ee80ac8457e872e19cefae267af58285ed5561f5032de4b1` | `6c65033c907efceb3fe1e9d2b208195d66d39497ddbc40cbfbe39aa3128e7441` | 收敛 | 界面结构、文案或纯领域契约适合分批收敛 |
| `browser/DemoExperience.tsx` | `5ef0240e1f8f6e7286f8c2b1460efe50974bc82f78441b0f71f2caa399f91395` | `ee5ac3fa5621183863e4e564a0cda71a4d6ef70eaf1a32471a59b82c61b73cfd` | 适配 | 共享接口和交互契约，运行时差异通过 adapter 保持 |
| `browser/PublicSite.tsx` | `523d5e466c8071e30d27ea6c3903d499e757106e9e8cdd4ee78e30e8741d204b` | `87e5b73983d2aa13d4c754d7828aaf18749b5073616f9d311d54a5456cc3f562` | 适配 | 共享接口和交互契约，运行时差异通过 adapter 保持 |
| `browser/Settings.tsx` | `df34542516b3f1c085127ef3a4cba2bd2ed5a50247894d2de4b4714247a78f3b` | `cb843ddb09d281ca850301119e1f799e7d2b0c37de00b09bc599197295ba3fde` | 适配 | 共享接口和交互契约，运行时差异通过 adapter 保持 |
| `browser/Showcase.tsx` | `3bd7fc8ff1ef84a60360fd5fe7e207a5fbe9f667e6f31be87736c21387516217` | `27cf12c9426f38642285797ceb8226f81db5a84bdff3d8c95d69b886c4ec0030` | 适配 | 共享接口和交互契约，运行时差异通过 adapter 保持 |
| `browser/Start.tsx` | `03c6e21dec093b02c614e2426c177b983bdd2837f587b847d1d7d98e5cfc1201` | `0d0f1377c577a470a446ec7672ba662fdb5a95d7d12655ee44d8491df710c62c` | 适配 | 共享接口和交互契约，运行时差异通过 adapter 保持 |
| `browser/ToolsPage.tsx` | `b2d4aa36aec16b7acfac220ed709ce1f3c3c801a9a9ee382e8f852dcb98cd473` | `e6db91be1adc18a6c5f04c5750f0e165375e4f7b7a92c7ec532cb29e42a9e4d8` | 适配 | 共享接口和交互契约，运行时差异通过 adapter 保持 |
| `browser/ai-studio.ts` | `92713f3b8a275d3795aede08bf46e1fcd6349393d91be32a1ef8cf3d4d24da51` | `d82af4bb53979a5b7b8127f4d526415226b62ecf8df4c6a5acdb345e0ed22d6c` | 独占 | 浏览器、桌面、文件系统、worker 或网络能力不同，保留边界 |
| `browser/api.ts` | `35cecc514e255ecf0f0ee922e32eb68ffff370b47f2a34762b3516046c6ec49e` | `95ee615bb2285d64fa50ba00e4f894999fe1c52790e510963c1d705204db8512` | 独占 | 浏览器、桌面、文件系统、worker 或网络能力不同，保留边界 |
| `browser/browser.css` | `4bcffa6e853b9e17f18e2d28cb1224c09a287802eec7789d2a8055d53a8eb089` | `0f3a04d54fac837a2379be43e8920f49b74dfefe45805cbe718fbea6f4f41888` | 独占 | 浏览器、桌面、文件系统、worker 或网络能力不同，保留边界 |
| `browser/cloud.ts` | `9469fb98eacc23804573e0d9ac4fc71f8e4038bda63965878a4723e6161fc513` | `6be733235cd6b4d23ea99f437840d81a91f06a6cf6b28b34ecf490280f9c6cdd` | 独占 | 浏览器、桌面、文件系统、worker 或网络能力不同，保留边界 |
| `browser/collage-render.ts` | `b6b51df48b245f035f00d195e8948eb4ca0e476e85e0c59df62609da8f3a6887` | `867a1d545ca837951678cdc73e7db34282d375141aa4ea2dc68bc6f53d384a0b` | 独占 | 浏览器、桌面、文件系统、worker 或网络能力不同，保留边界 |
| `browser/collage-session.ts` | `9d08f5248f02b560da63553a5605f0dd546c724a679dcdaab087916b4c97f675` | `505ac79385802a1fc02d32775ee7bd4b559d2b4b416bf862b10dc82061dc1aed` | 独占 | 浏览器、桌面、文件系统、worker 或网络能力不同，保留边界 |
| `browser/collage-storage.ts` | `9fbfb3323eef09b5be875e52e3006cd90c0e7722880a320810c385513b42e9a5` | `9b1ba3458e68fe0638bf6e345ed34353cfe9a00c6b9adc7e7f2b5f95a9a17e7a` | 独占 | 浏览器、桌面、文件系统、worker 或网络能力不同，保留边界 |
| `browser/collage-worker.ts` | `cb48d40daab13ac6573320a67e27e47670df9921426883cefd7556d839ff913b` | `b6ea28f802fca0a171d0aa046ea444e6c0b4dbc703c77b03da8356f3ac5f0697` | 独占 | 浏览器、桌面、文件系统、worker 或网络能力不同，保留边界 |
| `browser/decoded-source.ts` | `685dff55b94faef0eeaca1c43de8ba49a5805a33c839d3dbf3e42535e9cbefce` | `134f7cd1183f99fab26f9179f80f96ee63f6c72e9b91c480a05de0df63bb58f8` | 独占 | 浏览器、桌面、文件系统、worker 或网络能力不同，保留边界 |
| `browser/demo-experience.css` | `10c80757669694469a9127b9f09a240424b2fc8d6c439f97939d94350da0706d` | `fbd58be54302f3f5cf6df4ccde951941752cab3075d9153bb4307fbe86ece062` | 独占 | 浏览器、桌面、文件系统、worker 或网络能力不同，保留边界 |
| `browser/derived-graph.ts` | `7ee647f276a74399e6c6a5734062434a8e36ed69df8264521b0dacb10bac4749` | `395a26171261ecceae69290e04b2a00d2402d6c2dc165d318188c85a89780ead` | 独占 | 浏览器、桌面、文件系统、worker 或网络能力不同，保留边界 |
| `browser/derived-recycle.ts` | `ec61bde046ea5e4fabc51e399d805b6409ed50467b7fc196cffb96fecdd8bba0` | `65bf728d4bdc58da2601c5d24739d642be76eb718e81dab16c5cd2012a8fae4b` | 独占 | 浏览器、桌面、文件系统、worker 或网络能力不同，保留边界 |
| `browser/edit-session.ts` | `40c3ae00a915b551247341709817281485bfb4f3099f84d786f99bcdd6ea9b09` | `363353db5973bad6cfe26f44226c53ef5b142426327bd3780980a302e9d22ed5` | 独占 | 浏览器、桌面、文件系统、worker 或网络能力不同，保留边界 |
| `browser/edit-storage.ts` | `be29fad81d3ec4c9c317359f52fa3cab0e20574970032de825045ef8f27e4409` | `7b96453fff422faca062ea6116f1cf2745cc53e4720080898b45d0bbc2819140` | 独占 | 浏览器、桌面、文件系统、worker 或网络能力不同，保留边界 |
| `browser/edit-worker.ts` | `6cd67056fcd346dd59addd43ff1734acd37560ea1dd5e7076bdf3cf306854a5a` | `d786de22241aeb823cd3c74b54d79ebc2281dc10374040ddb11072aee28d0be5` | 独占 | 浏览器、桌面、文件系统、worker 或网络能力不同，保留边界 |
| `browser/editing.ts` | `e73211c305ca4474dd87b973e284c3f7d75c53a70baa8c3e5bc2e37a497636a7` | `144b7b1461c096e014b3f67652291fa64ac208c0a00cd578e9aa1f29df4a95bf` | 独占 | 浏览器、桌面、文件系统、worker 或网络能力不同，保留边界 |
| `browser/editor-adapter.ts` | `c7c84e4fc2b69cba867f13dbb8bf16539fdd9e7f86ec0476509f909af6b4f420` | `9ed2adb199d2811b5639bb4daeb447be7174fa492965057cddaeb1de9c9e98d3` | 独占 | 浏览器、桌面、文件系统、worker 或网络能力不同，保留边界 |
| `browser/facet-options.ts` | `5d9f28763b4f9a46cf17fb50975a49bfaa1f9ad8540a11063bd5730ce41ceeeb` | `81a4dc79f42e6759239d078c3f9ea46868cbb4be3c663122e9adb1beac32bc84` | 独占 | 浏览器、桌面、文件系统、worker 或网络能力不同，保留边界 |
| `browser/frame-v2-render.ts` | `496decb087984c8ae26a54e2479070c5701c21f2ca0bad69a591538279818e5e` | `0f1525b3161de3893a8e4daa4060f8cd9c15d8ab98a639e88843eb63c1dc2536` | 独占 | 浏览器、桌面、文件系统、worker 或网络能力不同，保留边界 |
| `browser/layer-render.ts` | `c53db9adc153ac3e2fd6236fda953694d0fc822c2842f0b3dc2945eeb8f0af5c` | `7ed48f6f05051d0c3cd4ec54f29f08d922fcf74d1489e9bc386932278ed3a843` | 独占 | 浏览器、桌面、文件系统、worker 或网络能力不同，保留边界 |
| `browser/lut-folders.ts` | `e8f267753ac8b7a5f7ab18eb067c02ffcc55273515f1ebb933ff7e332cba271c` | `906ad353a02c988e0acec6adca23431eb739ea8269f452d63db318fbb056e689` | 独占 | 浏览器、桌面、文件系统、worker 或网络能力不同，保留边界 |
| `browser/lut-storage.ts` | `9a47c4c1e45714e2206edb47796677e6b42dc939b17fae9e04ce6b5bff4e0b3e` | `d1661c20401f605502248c3f7c57ced50314f3289f3bd0ba88906253ea47018f` | 独占 | 浏览器、桌面、文件系统、worker 或网络能力不同，保留边界 |
| `browser/portfolio.ts` | `910c4a6f36b47a8ffa91286b42d440967248ace5bfd72697753202f6320a8b8c` | `6f4cba9bdc60bab6ef44056ad9d0594efc1046f95a12030be587ac20ab5074e5` | 独占 | 浏览器、桌面、文件系统、worker 或网络能力不同，保留边界 |
| `browser/public-site.css` | `7d8fca66b69802012f6cda24d49420b5a818be079db315684ad270c71fc3e512` | `a7575593a0ef8bd909ff01fe28dfeaaea21e70b5eec8c109e8c3053e8b227848` | 独占 | 浏览器、桌面、文件系统、worker 或网络能力不同，保留边界 |
| `browser/raw-decode.ts` | `6fefcc9cfbf5b08736592adf67ef81a68c7916e60738461915e22cd09bac137c` | `8f38e391ec2603007df87bdcf830beb630dc3b8afe9fab37a2ece888f09bcdfc` | 独占 | 浏览器、桌面、文件系统、worker 或网络能力不同，保留边界 |
| `browser/raw-file.ts` | `4d12b656ea0cd76f59c55a1c69723f5e62f42ac981f558f93ee42f0d26767eb0` | `20a705ef395f4d33145080354387cc9960efccf89a7675f4034838ea7a5f0c58` | 独占 | 浏览器、桌面、文件系统、worker 或网络能力不同，保留边界 |
| `browser/remove-photo.ts` | `47bfe419ebbf31515b7075ac4e7aeac561ffc1c1ae69c4b5fa197d8f5e309363` | `d477c88b71763ecf56e3e0366f461f6121b6e9b7c9626f31e3c2e65d605ef36a` | 独占 | 浏览器、桌面、文件系统、worker 或网络能力不同，保留边界 |
| `browser/render.ts` | `6ca337d9984720cf872cb7f318dda573c300cc6a297d9fb48bf3484086e6d5a3` | `8d5864d6396a9d8fa8289f5309e2d8d1f0ee2b0123c4d23481a609eb0a0c0d84` | 独占 | 浏览器、桌面、文件系统、worker 或网络能力不同，保留边界 |
| `browser/similarity.ts` | `ab969a814d4a14a370ec221c8ac7d7c45e557b2a9d36a740ecd6212aa3e88bb4` | `9be4da0f6506d038ab6f58b048fea86827fca0104044d4058685a34f567670f2` | 独占 | 浏览器、桌面、文件系统、worker 或网络能力不同，保留边界 |
| `browser/source-monitor.ts` | `39c86c58de8076a4008398656cf80352e6373e1de031a5d614e5a664dcb68aa4` | `a73c34d2f8515e5d653426fb093aae50e6f0a98a9536abe181826cbdc9d161a2` | 独占 | 浏览器、桌面、文件系统、worker 或网络能力不同，保留边界 |
| `browser/split-storage.ts` | `dff0377cef42a5e3f63e9f80ddc79a15cd8ff215d917650630b03a2552abd8a5` | `b8d51de31fb4544f2f78bfb79e30f83d5f17a859d920ff70de89cbf8ccc1519a` | 独占 | 浏览器、桌面、文件系统、worker 或网络能力不同，保留边界 |
| `browser/statistics.ts` | `46125961740304da98d0f86e8c965e1177202b2bd26e58f8c6faa7f7a96bb80f` | `76bb20751ec7b2095f9602a0619a91f11d8843f07d2a66b591db0f90ee35dda3` | 独占 | 浏览器、桌面、文件系统、worker 或网络能力不同，保留边界 |
| `browser/storage.ts` | `f113a4e4a5fe1c468e3440e6b1903379ef424265088c1764ce2089cb262e9c01` | `5b7258270be6b59f681bf7811b5480dcf62c2e73a27d35e4d94a6ec8b329463e` | 独占 | 浏览器、桌面、文件系统、worker 或网络能力不同，保留边界 |
| `browser/studio-cloud.ts` | `5e880f695280d7c8c6cd8a60f82f7c4ddaa7eb684645d357c219e00f8118d0f0` | `abd4d5c75ee5d98013a284f5ec5660b2d44b902070476ef4c0a6bf84e0011ee4` | 独占 | 浏览器、桌面、文件系统、worker 或网络能力不同，保留边界 |
| `browser/task-service.ts` | `4aa359a9bf017b157bb0766864452c32ecf229e1b3962226c3901d2db4aa9bff` | `7b5026b440d2f16ff8ebd63b0dea154f751c4eea7bdc2026a3734889d908f878` | 独占 | 浏览器、桌面、文件系统、worker 或网络能力不同，保留边界 |
| `browser/text.ts` | `6840494b56ca7248a6f8291f6e307e73ba4113e111f881a1938a63def2173a15` | `03fa93a91b215c65f5d968e1147595cfc66430e71cec54f899a9d47e46969d7c` | 独占 | 浏览器、桌面、文件系统、worker 或网络能力不同，保留边界 |
| `browser/video-storage.ts` | `93d0fceb170bb0e8b9c168400fbb964c09c7d040f21adca222e14ef0793ecdda` | `4257d6e5fce03ea6e0e97fc8b1b6f62c21a7aef46e4643eeb00f223df8c80780` | 独占 | 浏览器、桌面、文件系统、worker 或网络能力不同，保留边界 |
| `browser/vision-models.ts` | `e904abfe57e787d9380bdee0746d83f4ae9f1a9ccb84b391f7307204e01ae7e2` | `3479976cd8c7eaa9c3ccd666cdbaa203f02ff5b0bdd326e08b328ef64733a046` | 独占 | 浏览器、桌面、文件系统、worker 或网络能力不同，保留边界 |
| `browser/vision-worker.ts` | `0a5c198c4987cb4261944f6636067ace39af59bd0c9c6c54698daa210cb89570` | `0a1419e8b6b27c630c5d4d80c5180762b867db26b359ebea558eef45500aa58d` | 独占 | 浏览器、桌面、文件系统、worker 或网络能力不同，保留边界 |
| `browser/worker.ts` | `61e94a9659349cbb089e4cd3e68bf3e75904825296beaa512f3a03cb8b4e14e7` | `abd87eb47414b2a8729dbd840fc429e5b8f53f2d4c5af09ad1905ba0f585c139` | 独占 | 浏览器、桌面、文件系统、worker 或网络能力不同，保留边界 |
| `components.tsx` | `4a26ff0e7f5d9638aec821bd1db554b545cf3ada0cb009edba670b34de77620c` | `224da72f079ae605a9f99531c9b4bc518655c93c45deb061c350610399035d24` | 收敛 | 界面结构、文案或纯领域契约适合分批收敛 |
| `core/ai-studio.ts` | `5905e224fcd5d262c30e09930d762e127ed22af8941f4fb37d81ccee65fa1ee0` | `dbbbc5e5da7c0054bbf4fc88ca7b3af122a007fa190c99b71f23848609f691f5` | 收敛 | 界面结构、文案或纯领域契约适合分批收敛 |
| `core/ai-styles.json` | `639749346e04a15a6705aae8de76855767b041d658d679d2368ab9f151236709` | `785b0bef56e7d6f23a6277621abe1ca7853f746b11092bc03973eb7c44ce0b3e` | 保留 | 运行时数据或模型清单先保持双份，后续只通过 schema 校验 |
| `core/asset-origin.ts` | `7b7fed505da3e2c504d841bba092b426b26fe7ef18d89c25a574aa5d9ce66bc9` | `8106d3a103e535120334ae9859c1cf1036a0cbfbb7feb57b8d3947a0d366345f` | 收敛 | 界面结构、文案或纯领域契约适合分批收敛 |
| `core/camera-name-map.json` | `ae20d2a00310295a853302389dca0c6db0288945584f66d443f6fa409989a9d7` | `2a40460cb75a3f4398aee225f8ae50fc1fa69023d024cb08adbf6a4c6574d255` | 保留 | 运行时数据或模型清单先保持双份，后续只通过 schema 校验 |
| `core/camera-names.ts` | `c4487b567f87a001595b8badcba099cd80baec7759464447df7e28c500bc50d7` | `014bdf3c0b736c13f7520f526748fbb9ef36a98b26204d4186759c51d6f79c13` | 收敛 | 界面结构、文案或纯领域契约适合分批收敛 |
| `core/capability-adapter.ts` | `c1e69d2721dc6e902d340fb0f7afb4e56cc0d3bafa36577e87df85094b606bae` | `b352c9e6214fa8a43677332b2fd8f2e8636ba3b5b4d91fbf9b67fcc5c10ea575` | 适配 | 共享接口和交互契约，运行时差异通过 adapter 保持 |
| `core/collage-book.ts` | `3eba735e77651dfd8a0fcdd1c655b1637f9c53c497caa4eceed80def6083bdbe` | `482677f33fabf3c3a2c12f55f82769ee452694c9b5521a3383cf2998ade09496` | 收敛 | 界面结构、文案或纯领域契约适合分批收敛 |
| `core/collage-preferences.ts` | `9adb3924f62a810d7dd6e6a78b014f5360131ef35a5275a8bfa298832ed4cde7` | `9c17b6b14f90accbe271dccbcd9ba69737b8abbf695b8740d0aa901240644155` | 收敛 | 界面结构、文案或纯领域契约适合分批收敛 |
| `core/collage-project.ts` | `3835bbe23b3558f52c0d4c496418cff2b4052cbd368e70c4d3d26f5aa9f6b01d` | `acc0ea2df0c7f350984207a38246b7fa08fc325dc3e040d2edc9b478f8ba6c86` | 收敛 | 界面结构、文案或纯领域契约适合分批收敛 |
| `core/collage.ts` | `f4c466d39b9a28782eb30227927e402707f8d55381f1ffe0ca715e2b3fc90f30` | `bd876959b8ea78b06d0ca0a136f42e4ded0399ad5f11d9a375886bdc4310b4f8` | 收敛 | 界面结构、文案或纯领域契约适合分批收敛 |
| `core/composition-recipe.ts` | `639c5800f05684732941e55a7ea6b7d39f100b5a87182b51f42c0beba128f570` | `daaba063a646f0ecb8610a9b30bf15a7ae90a1142963e05d4168c54de6fced3b` | 收敛 | 界面结构、文案或纯领域契约适合分批收敛 |
| `core/derived-graph.ts` | `4a10f981c9e8e2f3006653e3a05a236e65d637939efcc1e4ea4703eaf21b07e5` | `5e7a267ce94c31e844e41997837d25c1a6e0eb7256a8cc7ec2ab536d1896d0b8` | 收敛 | 界面结构、文案或纯领域契约适合分批收敛 |
| `core/discover.ts` | `d105ed003a63b5a533107a65cc22c13f8f7aeecf60478c182a3574ad05f4589c` | `df83898a7c93d44fd81cb71a763fb0b0f5f2044db3f2aaa7e06d283c15a9f6e0` | 收敛 | 界面结构、文案或纯领域契约适合分批收敛 |
| `core/edit-lineage-graph.ts` | `e847557a14393339e408f7f49572d5756a910c6bbd583f10903fae93dc621dca` | `5a6c16b21b42bbc63283688a42f80c9054cf1f4e47f53169f987d8b70ac3a005` | 收敛 | 界面结构、文案或纯领域契约适合分批收敛 |
| `core/edit-lineage.ts` | `b008f8a52fb6194db5823f8fe434fdc06031d8bd932c376a9618dc9bf8980eee` | `f04ca51c2c77eae5db24a89f2514b83f8b2196c5c2eaedb0fe37b1f4c5d3461c` | 收敛 | 界面结构、文案或纯领域契约适合分批收敛 |
| `core/editing.ts` | `64091119cb819877b911a244bd6bd760d3b042cca84ad2d99a52d246d482663b` | `f66969e446059c9894b2da127dc1f4b8bc3f69afe59358cea60f4584bd4c9018` | 收敛 | 界面结构、文案或纯领域契约适合分批收敛 |
| `core/editor-adapter.ts` | `d6c51beec1bffa543f966122235192576e33e69432ee29f93e959aa5592e40d9` | `05d3efffb1ae9fac373e933885a9b2d63044b468b4ea246af145ea58bfc4f553` | 适配 | 共享接口和交互契约，运行时差异通过 adapter 保持 |
| `core/frame-assets.ts` | `7e371467b4c9d4ae2d9ad6ca25d2cd02622bb61843c4f6152c35cff7687e1bb8` | `8e27c15c379a86055bc927218738c294f32b6ef8fc9ac696c754c2c2699a7563` | 收敛 | 界面结构、文案或纯领域契约适合分批收敛 |
| `core/frame-library.ts` | `7c98131e7b2d39b0ba9d32ee6fd0e7258d39108b3e0e368dc96acca76bbd4725` | `752488c045168d15e437d0ce33eebecc28bc1f2ac4eb76f6e62c99ac7575cddf` | 收敛 | 界面结构、文案或纯领域契约适合分批收敛 |
| `core/frame-templates.json` | `be6d5e05c89d5b0331d9590f33dae730fdaa469c325aaca367128680a6fff44e` | `8c80b7ca32025d8a7424e51c8b961a66d3b8ffc06673008aafc799cbcded8f48` | 保留 | 运行时数据或模型清单先保持双份，后续只通过 schema 校验 |
| `core/frame-v2.ts` | `d04e4e37e4e7d895783f3e19839ce31b008b0fd86670ca9c81ff12f4fb9b73dc` | `8478bad1aec7791e9a9e53ee7fa0e041aa0d8cce9642ace33853e3ccfe939684` | 收敛 | 界面结构、文案或纯领域契约适合分批收敛 |
| `core/inference-adapter.ts` | `76bce457e13fb48498998fc27ce47a0602ecdb5353788ffa788d4e7c83bdec18` | `b51ff1f3a2677dbd66a38656184dcb1f78756172361941f7df100bbb44d185dd` | 适配 | 共享接口和交互契约，运行时差异通过 adapter 保持 |
| `core/layer-recipe.ts` | `bd622cea7202b8ef593d619b8ef6e19216268ed9f5665e5a4663ef6faf8be72d` | `25b09199a9db62f92fd9747cc9551e30385a50994d9f7d4d31264239c732771b` | 收敛 | 界面结构、文案或纯领域契约适合分批收敛 |
| `core/layer-stack.ts` | `9f56ef4f67a6bf76d33ea71cc16eb16a21ac17003896579acdcd9af4b790d0ed` | `0701fc0c3111009b64f152056a7ded202c76e42742648bdda9813d568e899e0c` | 收敛 | 界面结构、文案或纯领域契约适合分批收敛 |
| `core/lut-context.ts` | `a9c7569687da61d3776022ada372f5347f051424750a9e5604d3ab79be1fe5b9` | `6cb85e95a8164e34ec0f5cf08a93ec45688591bfb52fc736dd52dfec409acc51` | 收敛 | 界面结构、文案或纯领域契约适合分批收敛 |
| `core/lut-contract.ts` | `652f9cff74ba7bee06d26c5897867f7d9cc4532dc707d6058421cd4ed25683aa` | `d5613a8524c0785eeed683f818d297f94ba3816d302dae406548fd22450de453` | 收敛 | 界面结构、文案或纯领域契约适合分批收敛 |
| `core/lut-folders.ts` | `f699810148042469c730227110ca1a18042c0131c8313f133060d3dc5153f6a6` | `dfe41252466f58abeb130752a085ca8c63e3f40f40cff4a8c254cd0c870184a5` | 收敛 | 界面结构、文案或纯领域契约适合分批收敛 |
| `core/lut-library.ts` | `5b17d95c4a169d047809ca964d641da307c5e1144fd037b8e95e97a4c284bf60` | `98f97d7c394d476d377ab75ab63f52cbeb5995e78b8ab27cb61b9489b975edb1` | 收敛 | 界面结构、文案或纯领域契约适合分批收敛 |
| `core/lut-log.ts` | `14383cd9cbe26acf755fcddeb89bc7dc39e477935893f1488957bf9a8451aff7` | `3cd10b77f8aeef58a03c8539bb0fc0f18a7b5d5e7c71305a9e9fb4bde7027072` | 收敛 | 界面结构、文案或纯领域契约适合分批收敛 |
| `core/lut-recipe.ts` | `6a4c8cfdc004409e25ea74b86fa59651e3ee62c9ebc1d8100a14c6c95bac700b` | `2c64a8d9aef9563a0d628cd5a31ac9368103dcdc5f607e1fb3a484a8f5f3a1a9` | 收敛 | 界面结构、文案或纯领域契约适合分批收敛 |
| `core/lut-view.ts` | `f3ac4643ab1e3fdf7fffdd001561fcd3a8bfbc12ed5de43447cb7c102e54499a` | `6ece78d440b51e1e3a6cb774eaa06ec299ff7407ec338c63c18e7d29c5265606` | 收敛 | 界面结构、文案或纯领域契约适合分批收敛 |
| `core/media-source.ts` | `1dbb2fd3ed39cd8890d7ac46dc644c34901bb4736f1cc7921d1110d928d2ce2f` | `883513e392c56688f40ab470191dfa58035cacf08fabac14d10a6b25682361d3` | 适配 | 共享接口和交互契约，运行时差异通过 adapter 保持 |
| `core/photo-facets.ts` | `9adf0d1a085bf1b4953f0c5d0580fb001bbf989a87874251feff28f6b669f722` | `a82c6752659e6df15672d01d5e432c872cfbe5582542dc613a48321f95229d0c` | 收敛 | 界面结构、文案或纯领域契约适合分批收敛 |
| `core/photo-query.ts` | `a0c26b0517a417f2b17cb76f3d1fb5b77d201e5cab065df2c84593083276cbb3` | `32e958171e58eca3ff3c006a7a1b44a5f66aefc05cb713cd8af10f8e0922e3d1` | 收敛 | 界面结构、文案或纯领域契约适合分批收敛 |
| `core/preference-store.ts` | `22ad5666c11bf1e8cdee9e25925b40b18744bd853fcc6f93cf73209d9975db4d` | `beb69bb2e971cebb261073cf909abb631a882637e758f0b1bc7de482b2ba89b5` | 收敛 | 界面结构、文案或纯领域契约适合分批收敛 |
| `core/preferences.ts` | `1cc1a32262064bad981b504c6d9d2f1cccd5b1d76f9a0fd7a949b70a8acc6940` | `d9eb98a27b5485b4e6056a03e06e9efc9bf74b9036b5e36fb0f8fef94e56065d` | 适配 | 共享接口和交互契约，运行时差异通过 adapter 保持 |
| `core/query-scope.ts` | `d9422f0b1982d5dca67b9ffe355cf5556e93b1381cbb3fb9d33c69c7a300e387` | `69982b9d7fbfb5327eb2038f2e208b2855fc824cbb653b5cc2648dd4e6d674a4` | 收敛 | 界面结构、文案或纯领域契约适合分批收敛 |
| `core/settings-transfer.ts` | `81ea5e265c368070b326d49d2666c6d3d21e548f30000817371de204626d8b1f` | `0cd2b4a19f48136b765e5c233552557a3c0b9cba2d657140028ed79d41526235` | 收敛 | 界面结构、文案或纯领域契约适合分批收敛 |
| `core/split-record.ts` | `e9e2815e65f197af319c2543b97295ee0c0e8fa1c1c2dfe2eea986909f729c20` | `861cdbfba9745cd9c4417c62215be952dcd1ea39e19bb29a8d776718cf6344cc` | 收敛 | 界面结构、文案或纯领域契约适合分批收敛 |
| `core/split-render.ts` | `9758726fbdd3d83be207e631f1c53f9596ef047b6fba20f52dcf6428866bc83a` | `e2629af916f5f56c37de907afed3ea8883dfa0e85be1878ef4d93bbca006bda7` | 收敛 | 界面结构、文案或纯领域契约适合分批收敛 |
| `core/text-recipe.ts` | `00b3d986dc84a212e1c8d28758a469d9e5b1bbcc9db72d2d8e8dd66b905165fd` | `73d5cae1f2f6864b7603a7ef440c721d83a04dd02ca9ea0a0dfa79fb2cedcdf1` | 收敛 | 界面结构、文案或纯领域契约适合分批收敛 |
| `core/vision-assets.ts` | `340f5bb19f0a584f84df5d496f6c3c1d8238c890ee47ea8758dd83818e3d0cb3` | `5c74e8f15fe7be838bf80c74cbb43654d56f20803e5f7065503a72c077a8540c` | 收敛 | 界面结构、文案或纯领域契约适合分批收敛 |
| `core/vision-models.json` | `73e92e4f540850ba9b1c13a4d01c643eaacc681503aef5dd79b7175afc61ce25` | `01c37176dfb4f40f74f4c3db741273c4559ff69afe39a7e44e7ed5a73d2d7fc0` | 保留 | 运行时数据或模型清单先保持双份，后续只通过 schema 校验 |
| `core/zip-store.ts` | `3690ae3093f4dd49fbcb978efd9656724836994cd340aed9756de7172ac7556e` | `bce981b747bee64a512f6520615fcc604c698ea6e8414321c30368a356cba5a8` | 收敛 | 界面结构、文案或纯领域契约适合分批收敛 |
| `gallery-cache.ts` | `739cff888aab834d32906d5dfe2017232de043cb6686b349fa428cd4c0a28e51` | `ae98f72fafd7093a59e3a7e76b34498d837944a1d854538f234c909d7d7cdf2d` | 适配 | 共享接口和交互契约，运行时差异通过 adapter 保持 |
| `i18n.ts` | `be1220fd568921662fdc9f975f235de190db194e783e7d6b8dc845beaf60e61f` | `a8c4847f7517657f4b04862b5c9455e40c005816f1b7a02e61e48e594548fe0b` | 适配 | 共享接口和交互契约，运行时差异通过 adapter 保持 |
| `main.tsx` | `a3deefe1015d94fd1596815dbc4250ba4a329528c812f8680b9a4f8f06e2e92a` | `d217e9bc0f6c5116879e0cf4003ddce0d177e1c2a62bb14de8e9db59c2e0f55a` | 收敛 | 界面结构、文案或纯领域契约适合分批收敛 |
| `media/MediaImage.tsx` | `7267867c7aa495c15b62ec1be735224cad31929bba9b6ad0edb37ada7004a9ec` | `1eefe3b38b596cf1aa3e2c4d8813e2a57feb617c807c4bd10b69cc7f21e9d352` | 收敛 | 界面结构、文案或纯领域契约适合分批收敛 |
| `music-layout.css` | `aa2c13e02de86e3c8ccf8911aca1d05f9e868d6f5b840780cec3a1cc34c2c5b7` | `cf6cd467242ba9af42bd9d777d5e062d1149f558c3840503755457c800a132be` | 收敛 | 界面结构、文案或纯领域契约适合分批收敛 |
| `native/editor-adapter.ts` | `aefee563c9b3f8b625bcd4f9afc25750143e9ebbb6d309ede2c518497ce30b02` | `bf3acd23fbb24576edfce92b5f9c37cf1e87fa8c727672f23eda513f1e9d3f13` | 独占 | 浏览器、桌面、文件系统、worker 或网络能力不同，保留边界 |
| `recent.ts` | `238997013fc3a4a05a9d182063f489fae8e2fb581d034c95febb3cefddf5dc48` | `6960109508ce22be862ceeb27fa17494fcee90ecf3991faa39aaeac2e16aed32` | 适配 | 共享接口和交互契约，运行时差异通过 adapter 保持 |
| `styles.css` | `25e677a3632025f17a9caf4a2ee036deda3be186de8dd0db4d55477c98b8809c` | `8f396c4fd809eb9fa80f127b3e91ff6c3c0f6414637cf5572b5f4fb0e8279b9a` | 收敛 | 界面结构、文案或纯领域契约适合分批收敛 |
| `types.ts` | `934b2ed52df69b4dd5c8fb3426b6e3f31e3abb374ef43828092de1cea4addb88` | `f09b7a9f1bbbaf3519e5f748871ddc461da913c5e4df435ad4c27a348ab22411` | 适配 | 共享接口和交互契约，运行时差异通过 adapter 保持 |
| `usePersonManagement.tsx` | `c9a856e802768818717aac90c30dcc48c204932f088be204498e371e1e2df5e0` | `1e836f3df0c970de9a80fec5a362fb45f60b78a70982d515b5bdb381c103afd0` | 收敛 | 界面结构、文案或纯领域契约适合分批收敛 |
| `useWatermarkDraft.tsx` | `b5e6f32475f6bb92f9fe11195d119b964892bf35634ff1cfecf972717bb8a4c8` | `7d3d23689f844aa3736ce25561871c5ed2c82c4de504c3b801eb0e713dc66c23` | 收敛 | 界面结构、文案或纯领域契约适合分批收敛 |
| `vite-env.d.ts` | `424faf9241dd699dda995b367ed36665732da1e6ec1f33b2fd40394488ecac92` | `65996936fbb042915f7b74a200fcdde7e410f32a669b1ab9597cfaa4b0faddb5` | 适配 | 共享接口和交互契约，运行时差异通过 adapter 保持 |
| `workspace/AIProfiles.tsx` | `815c5b9be46cee8f449279e0222aa13f5e6e8ce55d9cef1003294771988c92f9` | `bde481549c3a4e110eea05157823b0c78283de814134ec90d1b161e2e53dbc5f` | 收敛 | 界面结构、文案或纯领域契约适合分批收敛 |
| `workspace/ActivityCenter.tsx` | `f9a1e2d808715fd32c8c88770abf6f2644fb8fb43ebc2321dc774a0a4145dffc` | `abedd1d41c8ec6d8825eca8da0dcaa69dd4b3afddc8b5fcd61d4b2bf2b7a233b` | 收敛 | 界面结构、文案或纯领域契约适合分批收敛 |
| `workspace/AssetRelationships.tsx` | `729918af662eeafe0ec55720130fa4577a13b8c07166bce3ea9a0942b9af1bb9` | `f8381aa6bb71e15cecaecfe739c7ab72ad4cbbe580c8d29c76cac6be1f705dc3` | 适配 | 共享接口和交互契约，运行时差异通过 adapter 保持 |
| `workspace/CameraNames.tsx` | `55cae099839fee76230f59485f27c61394a430e9de021ca67782c4c3bd732a83` | `8df2f9b0be7e818bbb396a60ba85237648fa991e886f084545f92ca5dee97440` | 适配 | 共享接口和交互契约，运行时差异通过 adapter 保持 |
| `workspace/CollageOutputs.tsx` | `8d5adb55a53fc54e25b0bf338357852ea35d1a3f185b762c1038e460d864755d` | `3c6d0ad1ded77e8ede9a3f32bdb0719e9b245400668395ad87d313c3a319d89b` | 收敛 | 界面结构、文案或纯领域契约适合分批收敛 |
| `workspace/CollageProjectBar.tsx` | `800c384e878399e061d6c425553e500e43862d9351877a7b8d9004424d0ba1e3` | `8f9af5cd76426e7fd0eb21721faf70ed8871735003bdf45e38dad28ddbfbeec0` | 收敛 | 界面结构、文案或纯领域契约适合分批收敛 |
| `workspace/CollageSourceDetails.tsx` | `34cf0a061ecba18254756e1cafc263ff87d291556db4310d18e3102c9a6ea89d` | `7edca8280457bb4a2c4585c61d85e4a018e3eebf57f2ec92612b37c02b378015` | 收敛 | 界面结构、文案或纯领域契约适合分批收敛 |
| `workspace/CompositionCanvas.tsx` | `6db4345b5857159a984498ecbbbfe078fb3c0fb04f6695396edea4b5488b8edb` | `eef65935601b01510cb46d875456de30a7bd8ec8f57ee1d078955c75c07393d1` | 收敛 | 界面结构、文案或纯领域契约适合分批收敛 |
| `workspace/CompositionPanel.tsx` | `bf589c60cb4cd120e8d3976c8f8615c1d05262a058d24afb115965dafae88bfb` | `dc4c1bee7488a35b948076b7933dc74570fafb0624640348da8975babe6ce72b` | 收敛 | 界面结构、文案或纯领域契约适合分批收敛 |
| `workspace/DerivedRecycle.tsx` | `b78ad936f898a7baf259bed9ebbfebac8bfe70962b36fc87f282a043ad935a3e` | `80ea56f95c69f7ac7fee257c828e8ad7b62462846096f550398f5074f973bb3f` | 适配 | 共享接口和交互契约，运行时差异通过 adapter 保持 |
| `workspace/Discover.tsx` | `cd521da4deedfbd770ff7a42db24be269e1314d29e822d0af283cf1c18f71d13` | `52b12a5e09e795521fef2e898a21e4a6b8edaf5d131c7c9f6dea422f8d119abd` | 收敛 | 界面结构、文案或纯领域契约适合分批收敛 |
| `workspace/FacetBar.tsx` | `f62f30a90c4b5b5d3bde7f716f288787f8f768019784d7075eda6613f10e2c88` | `479991f0c6e29f9f3ab980a907415e7ab08cef33af84398a2e0380284f214846` | 收敛 | 界面结构、文案或纯领域契约适合分批收敛 |
| `workspace/FrameEditor.tsx` | `67273467b71a5dbd3f24dec71e3e4d2ddf2c76cfb32f655569bf27acec72fde1` | `398e37b1fe457754ebde2f1d39f1dd7c4cfcda8bcdb12dad50e02246eb650e48` | 收敛 | 界面结构、文案或纯领域契约适合分批收敛 |
| `workspace/LayerCanvas.tsx` | `0d61ff093cd1bf9ddbd338bb7b8c5f8f9ae54134d9c63aa2d3b4156126303ad9` | `cf4a5d6b299363e587facdf99107069730f8d09693201dd949dc25dd055d4db7` | 收敛 | 界面结构、文案或纯领域契约适合分批收敛 |
| `workspace/LocalVisionPanel.tsx` | `1ed329299639237c82f4f5cae6da81b6c383b06cb88d4d206ae4210181a407c6` | `32273ac407b285a330b392dee85c91c0c1d76850bf11671088dd7f1d528c8b9a` | 适配 | 共享接口和交互契约，运行时差异通过 adapter 保持 |
| `workspace/LutFoldersPanel.tsx` | `78df1791190a18506834971a70f9ec768e33d076d87dbf72ca8b8e78a4a926ea` | `64386bc142dd5c17e95962793e9070ec4346f3fa644029ec20faa8c5ef7d3e1e` | 收敛 | 界面结构、文案或纯领域契约适合分批收敛 |
| `workspace/LutPanel.tsx` | `593dbf4fcbb6c265bda385ef13e8250dc0a1cd02dd5de9e09f82c2fb097f0e25` | `ce37decbd187413e9b59f7ffbf224122c69e8712c8f567df7130b8a30faa13be` | 收敛 | 界面结构、文案或纯领域契约适合分批收敛 |
| `workspace/LutTree.tsx` | `c92816b8a8cfee6ad561b15ba2f7b977db7ea82ce54e7ae17cef68eab013c0b1` | `8a6774266c2bd26012f1eabd38aad179e853bc47382fa9c77c68ec2006bee601` | 收敛 | 界面结构、文案或纯领域契约适合分批收敛 |
| `workspace/OriginalFileActions.tsx` | `b060cb47f2236e844ac4d713449ad25fb2215a2b0231cea8918bd8d5bebc95bd` | `f3c2a59c5c3117a9f1291a95e1cc942cad404819469832bf0b9cec6182d865cf` | 适配 | 共享接口和交互契约，运行时差异通过 adapter 保持 |
| `workspace/OverlayPanel.tsx` | `610ae232302830b59e63da8490b615e6e053ed868ae575adec479737b3c4094e` | `4cafe75265b0309d306549c8665e18826dc48e3bf90ac2c485735dcf57d2b661` | 收敛 | 界面结构、文案或纯领域契约适合分批收敛 |
| `workspace/PhotoInformation.tsx` | `b5a0def932062877fbc0b56fdbb14727a8a4c820ef195f90f6536942dd3c3dc6` | `540c7048f7dc343e9f83dc6290f29b9b55d5532b3c8f3283a8bb01073556e29f` | 收敛 | 界面结构、文案或纯领域契约适合分批收敛 |
| `workspace/PhotoSimilarity.tsx` | `504a1b56632a2093e0324d20c8dfd3cf2b1d3ab79aca6d29440a7e1e0d099952` | `9b0ed89e3af56ea710abacf35e30a50c3324885178d3e3596cc65b08392c1943` | 适配 | 共享接口和交互契约，运行时差异通过 adapter 保持 |
| `workspace/QueryScopeBar.tsx` | `36ee038bd7ff5da5786a36dd4aa22594b6c8bf44df2bdd44eb312e19c0ab3453` | `36046e1bedbf2006d77eff0cea5d116c17d2fbfd61f18978e1d8c5617a0ba051` | 收敛 | 界面结构、文案或纯领域契约适合分批收敛 |
| `workspace/SettingsTransfer.tsx` | `2424218e5c83a1e1e63f61ac4898665343005247ccf9e341512ee6dcb6ec8e9c` | `9affe400935f638b5c40e2799dbdd4d04761a29a310728f339d7755e4785b637` | 收敛 | 界面结构、文案或纯领域契约适合分批收敛 |
| `workspace/SplitTool.tsx` | `641a7cb0f8415fe46027cfa9d77c6e2a268268b9f25cb10cc2d4444ec9872f0c` | `30aeb35b7ef14dfa9a9cdb35a838856441ee1961f62c35530ad5d0e03b7d7a97` | 收敛 | 界面结构、文案或纯领域契约适合分批收敛 |
| `workspace/TextCanvas.tsx` | `71c1fe8c4ba429855a4cc214085461b03852aed5025024e448472c49f06692fa` | `48416daedcc0505831a7795143dcf9a4e9aecff4651b9a63a228d4c82eb0ef7a` | 收敛 | 界面结构、文案或纯领域契约适合分批收敛 |
| `workspace/TextPanel.tsx` | `36a90dadfcc0aa2722295e6a6fa9b29bb3f930ae83892ac87d1c2eb241c36286` | `5e2f65fbc3b35e02d0c532b6a3def8c414dec7f3a98daa57a3e5e22b937bdcfd` | 收敛 | 界面结构、文案或纯领域契约适合分批收敛 |
| `workspace/VideoPage.tsx` | `3487fddb69e05c2e65154c52838ea712a837eb3b46b2be1a1fc3213aedcc8cb2` | `9d513d8f1ab040eec5601306ff0eba7f03c0dfafc94eceaea7b6ded4ad66342c` | 适配 | 共享接口和交互契约，运行时差异通过 adapter 保持 |
| `workspace/VideoPlayer.tsx` | `70047bf8d54cebf77c4d76059e0984d48e23d3b82625a6057332604e1619c499` | `49ab5c51354b5d33af78528e610d7f37510f4bf8bd3223021211677649ca07e9` | 适配 | 共享接口和交互契约，运行时差异通过 adapter 保持 |
| `workspace/ViewerPicture.tsx` | `7977c49134e57212259ecf519207307b7d4d7460eff8c6d291c719f3189810c0` | `565f10b14fbe85cbfe7f0a28408650bd7b064fe217d9a43580bc065345c5ac5f` | 适配 | 共享接口和交互契约，运行时差异通过 adapter 保持 |
| `workspace/VisionPanel.tsx` | `527201751a0eca36441a68e67f7e240dab86f75a9f7e31194529bc3397d04514` | `f4e95a76340606dcf48b01c0f9928fdc79e92f947acab4a04f36f555ca4c05dd` | 适配 | 共享接口和交互契约，运行时差异通过 adapter 保持 |
| `workspace/WorkspaceNavigation.tsx` | `8c80c82385025458270825064161ebd52c3a14cd34431c68c70abf3ac3b747f7` | `673c6b4559f856a94971649e535b0bafc2025fecd10ca7b1d17a4b6cbed7cf08` | 收敛 | 界面结构、文案或纯领域契约适合分批收敛 |
| `workspace/agent-render.ts` | `71a52d3eedd5cb0615ed46f3103f0288a6884f9c7b201b11714d9d537c7b07f6` | `a6dc5d9a57884709e6107497fadad549f8d5375d138f4614b7203538bd30f947` | 适配 | 共享接口和交互契约，运行时差异通过 adapter 保持 |
| `workspace/facets.css` | `49b586a6c4ad54147bc7d72638d4ae09bf82768374ad3cc8d3960365ece1c175` | `f7d7b489ab18f2153efc9e147de7e03a4e1829f03951a134abc0e4ceff92b18b` | 收敛 | 界面结构、文案或纯领域契约适合分批收敛 |
| `workspace/task-summary.ts` | `3fb1810cb9b21a9a466829ef25d5228669b961025d88c55d84a01a20b25f9989` | `eaa2fc82a4e5e8e725c846787d155e8cbf5b993289d4ce2ee67cff284485858d` | 收敛 | 界面结构、文案或纯领域契约适合分批收敛 |
| `workspace/useCollageBatchPreviews.ts` | `ba0d293150b570f5810b4fd0e5e14df205fab8e946e093af356e65983f14cf9a` | `255ae3b9194f5a49353ed6aa3c0b0462be9581f1fac3401f901f96d7f4cfc82d` | 收敛 | 界面结构、文案或纯领域契约适合分批收敛 |
| `workspace/useCollageGestures.ts` | `0de258ff7ab6b7d08ace3b786fcde642381ba16bf9271c970c7b7a5fd04f4651` | `2b937fa08fae4d13657b2228e42046fe5ab1091f0be25756d52da91ab8be9d79` | 收敛 | 界面结构、文案或纯领域契约适合分批收敛 |
| `workspace/useFacetPreferences.ts` | `dad529977efa401d4bf4fdba92ccc00d01d2eae995b88078cb8be7589ea1c6ca` | `950e3eae516f9047dd50afe665d7030dede3c01a9e2d8159ea864486942474d8` | 收敛 | 界面结构、文案或纯领域契约适合分批收敛 |
| `workspace/useGalleryPreferences.ts` | `57d77b742bde7f6333350ca63b9fb45a14454653f747ce9e64689bc1e69f4993` | `6ceca527abb15976fcb965c3d3cfad4c30472d4239710611f03451c9871ae1c5` | 收敛 | 界面结构、文案或纯领域契约适合分批收敛 |
| `workspace/useLutThumbnails.ts` | `84d5e09a543304015e9d7bc5f35649fa806987076b86762bf5a6ad1905c7b775` | `454bdb8012b7413202093da7a71b8a420653ccb9c294d065f91de293d1a75703` | 收敛 | 界面结构、文案或纯领域契约适合分批收敛 |
| `workspace/useSplitPreview.ts` | `09654e95c385fd4661896ef104ed7de39e54c8b41fab69ac6c5e30173cc5c8cf` | `dec5c71a4221d14f90e1ec921ed9cebd18298dec9d54740ab76c9cf2b18f41cb` | 收敛 | 界面结构、文案或纯领域契约适合分批收敛 |
| `workspace/useToolPreferences.ts` | `7446b942e01395e7b61c95d7f4ae1c4e6151608d041b3d10c633dfc639a8f7f3` | `feaa597ad88ac7425c40fce26a98e9357ef0a0c52007c70f9ef1cd1c55fd07ef` | 收敛 | 界面结构、文案或纯领域契约适合分批收敛 |
| `workspace/video.css` | `c0450a9874f653dc3cfd13366a07b7a969d134ba9a1e58385a9ebf11f20622af` | `57bce3a4e4aed47f9071576116db7b418657973fed2931410a458e96548227d2` | 适配 | 共享接口和交互契约，运行时差异通过 adapter 保持 |
| `workspace/workspace.css` | `b2a3bbe7cc11116dc8e80caae8f92013debea5ee6e56415f828b8d26becfe2ee` | `c0ac5020d18fc9a645d009b9532c095a683a0cd66a81aabc0e3ffdd92e6dd38d` | 收敛 | 界面结构、文案或纯领域契约适合分批收敛 |

| `runtime.ts` | `51163c268cad18028dada7173fa099c10ab3a1d4c4a8698e70e4c1ee76eca37b` | `3d855150d582cc6eeb91eaa679a7683190bf71f45e610892b04e3fe95f58af01` | 适配 | 桌面临时会话通过同源代理重写运行时可访问 URL |

## 12 个 web-only 文件

| 相对路径 | M0 结论 | 处理理由 |
| --- | --- | --- |
| `browser/LibraryContext.ts` | 独占 | web 端专属入口或能力，先保留，不向桌面树复制。 |
| `browser/ProductWalkthrough.tsx` | 独占 | web 端专属入口或能力，先保留，不向桌面树复制。 |
| `browser/WindowsDownload.tsx` | 独占 | web 端专属入口或能力，先保留，不向桌面树复制。 |
| `browser/memory-directory.ts` | 独占 | web 端专属入口或能力，先保留，不向桌面树复制。 |
| `browser/product-walkthrough.css` | 独占 | web 端专属入口或能力，先保留，不向桌面树复制。 |
| `browser/public-home.css` | 独占 | web 端专属入口或能力，先保留，不向桌面树复制。 |
| `browser/public-profile.ts` | 独占 | web 端专属入口或能力，先保留，不向桌面树复制。 |
| `browser/published-sample.ts` | 独占 | web 端专属入口或能力，先保留，不向桌面树复制。 |
| `browser/temporary-library.ts` | 独占 | web 端专属入口或能力，先保留，不向桌面树复制。 |
| `browser/windows-download.css` | 独占 | web 端专属入口或能力，先保留，不向桌面树复制。 |
| `browser/windows-release.json` | 独占 | web 端专属入口或能力，先保留，不向桌面树复制。 |
| `core/demo-sample.ts` | 独占 | web 端专属入口或能力，先保留，不向桌面树复制。 |
