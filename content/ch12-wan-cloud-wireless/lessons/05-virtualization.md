---
id: ch12-l05
title: 一台伺服器住好幾個房客：虛擬化與 Hypervisor
days: [54]
videos: [_S3greGajJA, swqADfQk2jM]
exam: [1.12]
xp: 10
---

# 一台伺服器住好幾個房客：虛擬化

## 故事鉤子

叮！封包城機房的伺服器越買越多，電費單比薪水單還厚。Rooty 嘆氣：「每個應用程式一台實體機，CPU、RAM、儲存空間常常大半都閒置。」解法就是今天的主角：**虛擬化（virtualization）**。

## 比喻

叮！傳統做法像「一人一棟透天厝」：每個房客（應用程式）都獨佔一整棟（實體伺服器），房子大半時間空著。虛擬化像蓋一棟**公寓大樓**：同一塊地（硬體）切成很多獨立套房（**VM**，virtual machine，虛擬機器），**管理員（hypervisor）**負責分配水電（**CPU**、**RAM**），每間套房鎖好門，隔壁漏水也不會淹到你。

> 比喻在此為止：套房的水電是實體分表，VM 則是共用同一份硬體，由 hypervisor 軟體切分資源；隔離靠的是軟體，不是真的牆。

## 正式說明

### 沒有虛擬化 vs 有虛擬化

- 以前：**一台實體伺服器 ＝ 一個作業系統（OS，operating system）**。App 全擠一個 OS 不安全（一個壞全部壞），一台一個又浪費（貴、佔空間、耗電，CPU/RAM/Storage/**NIC**（Network Interface Card，網路卡）都用不滿）。
- 現在：**虛擬化**打破「硬體:OS = 1:1」，一台實體機跑多個 **VM（Virtual Machine，虛擬機器）**。
- **Hypervisor（又稱 VMM，Virtual Machine Monitor，虛擬機器監視器）** 負責把 CPU、RAM 等資源分給各個 VM。

### 兩種 Hypervisor

| | Type 1 | Type 2 |
|---|---|---|
| 別名 | bare-metal（裸機）、native | hosted |
| 跑在哪 | **直接跑在硬體上** | 當作**程式**跑在一般作業系統上 |
| 範例 | VMware ESXi、Microsoft Hyper-V | VMware Workstation、Oracle VirtualBox |
| 場景 | **資料中心**（效率高） | 個人電腦（例如 Mac 上跑 Windows 程式） |

Type 2 裡：實體機上的 OS 叫 **host OS**，VM 裡的叫 **guest OS**。

```
 Type 1                       Type 2
 ┌────┐┌────┐┌────┐          ┌────┐┌────┐
 │ VM ││ VM ││ VM │          │ VM ││ VM │
 ├────┴┴────┴┴────┤          ├────┴┴────┤
 │   Hypervisor   │          │Hypervisor │
 ├────────────────┤          ├───────────┤
 │    硬體        │          │ Host OS   │
 └────────────────┘          ├───────────┤
                             │   硬體    │
                             └───────────┘
```

### 為什麼要虛擬化？

- **Partitioning（切分）**：一台機器分給多個 OS，解決資源閒置。
- **Isolation（隔離）**：一個 VM 出事，不影響其他 VM。
- **Encapsulation（封裝）**：VM 像檔案，可存檔、搬移、複製。
- **Hardware independence（硬體獨立）**：VM 可搬到任何跑得了該 hypervisor 的實體機。
- 還有：資本與營運成本下降（機器少 → 空間、電力、冷卻少）、停機時間減少、**部署速度快**（開一台 VM 不用等採購與上架）。

### 虛擬網路

VM 之間、VM 對外靠 hypervisor 上的 **virtual switch（vSwitch）**：

- vSwitch 的介面和一般 Switch 一樣可以是 access / trunk，並用 **VLAN（Virtual LAN）** 在 Layer 2 分隔 VM（例：兩台 VM 在 VLAN 10、一台在 VLAN 20）。hypervisor 通常會提供 vSwitch，也可以改跑 Cisco 的虛擬交換器。
- vSwitch 再接到伺服器的實體 **NIC（Network Interface Card）**，通往外部實體交換器。
- 資料中心常見：伺服器的 NIC 接到兩台實體交換器，用 **vPC（virtual port channel）** 形成 port channel 做備援（屬進階資料中心主題，CCNA 不考設定，知道概念即可）。

### 動手體驗（非考試實作）

- 若想在本機親眼看到 Type 2 hypervisor 的分層，可在 Windows／macOS（host OS）上安裝免費的 **Oracle VirtualBox**，再以 `.iso` 安裝檔建立一台 **Ubuntu**（Linux distribution，簡稱 distro）VM（例如分配 1 GB RAM、10 GB 虛擬硬碟）。
- 完成後的堆疊是：硬體 → Host OS → VirtualBox（Type 2 hypervisor）→ Ubuntu（guest OS）。CCNA 不考如何操作 VirtualBox，但要能分清每一層的角色。

```
   VM1(V10)  VM2(V10)  VM3(V20)
      \         |         /
       [   virtual switch   ]    ← 在 hypervisor 上
              ||  ||
            NIC1  NIC2
              ||  ||
         [實體 SW1] [實體 SW2]
```

## 考試會怎麼考

1. **Type 1 還是 Type 2？** 資料中心、直接裝在硬體 → Type 1（ESXi、Hyper-V）；裝在筆電上的 VirtualBox → Type 2。
2. **Hypervisor 的主要工作？** 管理並分配硬體資源給 VM。
3. **Native hypervisor = Type 1；hosted hypervisor = Type 2。** 沒有 Type 3 這種標準說法。
4. **陷阱**：很多 VM 可以同時跑在一台實體機上；別選「一台實體機只能跑一個 VM」。VMware ESXi 是 **Type 1**，不是 Type 2。

## Exam Keywords

| English term | 中文 | 一句英文定義（考試措辭） |
|---|---|---|
| virtual machine (VM) | 虛擬機器 | An operating system instance that runs on a hypervisor, allowing multiple operating systems to run on one physical server. |
| hypervisor | 虛擬機器監視器 | Software that manages and allocates hardware resources such as CPU and RAM to virtual machines. |
| Type 1 hypervisor | 第一型 hypervisor | Also called a native or bare-metal hypervisor; runs directly on top of the hardware (for example VMware ESXi, Microsoft Hyper-V). |
| Type 2 hypervisor | 第二型 hypervisor | Also called a hosted hypervisor; runs as a program on a host OS (for example VMware Workstation, Oracle VirtualBox). |
| host OS / guest OS | 主機作業系統／客體作業系統 | The host OS runs directly on the hardware; the guest OS runs inside a VM. |
| virtual switch (vSwitch) | 虛擬交換器 | A switch running on the hypervisor that connects VMs to each other and to the physical NIC; its interfaces can be access or trunk ports. |
| NIC | 網路卡 | Network Interface Card: the part of the server that connects it to the network. |

## 記憶口訣

- **「一型直接裸，二型住在 OS」**：Type 1 bare-metal，Type 2 hosted。
- 虛擬化四好：**切、隔、封、獨**（切分、隔離、封裝、硬體獨立）。

## Check-in

**Q1.** Oracle VirtualBox runs as an application on top of Windows to host an Ubuntu VM. Which type of hypervisor is VirtualBox, and what is the Ubuntu OS called?
A. Type 1 (bare-metal); host OS
B. Type 2 (hosted); guest OS
C. Type 1 (hosted); guest OS
D. Type 2 (bare-metal); host OS

**Q2.** Why do enterprise data centers primarily deploy Type 1 hypervisors (such as VMware ESXi or Microsoft Hyper-V)?
A. They run directly on server hardware without a host OS layer, providing higher efficiency and performance
B. They only allow one VM per physical server
C. They eliminate the need for physical NICs
D. They automatically replace Layer 3 routers

**Q3.** How can two VMs running on the same physical server be isolated from each other at Layer 2?
A. Assign them to different VLANs on the hypervisor's virtual switch (vSwitch)
B. Disable the physical NIC completely
C. Install a Type 2 hypervisor inside each VM
D. Use the same IP address on both VMs

<!-- AI-ONLY -->
**Q1 答案：B。** 中文大意：在 Windows 上安裝 VirtualBox 來跑 Ubuntu VM，VirtualBox 屬哪一型 hypervisor？Ubuntu 叫什麼？跑在 host OS 之上的 VirtualBox 是 Type 2（hosted）hypervisor；VM 裡面的 Ubuntu 是 guest OS。
**Q2 答案：A。** 中文大意：資料中心為何多採用 Type 1 hypervisor？因為 Type 1 直接跑在硬體上（bare-metal），少了 host OS 的額外負擔，效能與資源利用率更高。
**Q3 答案：A。** 中文大意：同一台實體伺服器上的兩個 VM 如何在 Layer 2 隔開？在 hypervisor 的 virtual switch（vSwitch）上將它們的虛擬連接埠指定到不同 VLAN（access port 設不同 VLAN）。
<!-- /AI-ONLY -->

## 來源

- CCNA 200-301 v1.1 考綱 1.12（Explain virtualization fundamentals: server virtualization, containers, and VRFs）— https://learningnetwork.cisco.com/s/ccna-exam-topics （經 WebSearch 摘要確認）
- Type 1（bare-metal）vs Type 2（hosted）hypervisor 與 vSwitch 概念 — 業界虛擬化標準架構（經 WebSearch 彙整確認）。
