"""Cấu hình tiêu đề, nhóm chức năng và danh sách công cụ cho giao diện chính."""

from __future__ import annotations

from dataclasses import dataclass

from wintools import __version__


APP_TITLE = f"Tiện ích hỗ trợ cài đặt Windows - Office v{__version__}"
APP_SUBTITLE = "Hãy sử dụng phần mềm có bản quyền hợp pháp, giấy tờ đầy đủ"
MARQUEE_TEXT = (
    "Công cụ chỉ hỗ trợ cài đặt Windows, Office và các phần mềm miễn phí, "
    "mã nguồn mở, phục vụ kỹ thuật viên hợp pháp — không hỗ trợ vi phạm bản quyền."
)


@dataclass(frozen=True)
class ToolItem:
    id: str
    label: str  # Dùng '&' trước ký tự gạch chân (mnemonic)
    icon: str
    description: str
    planned_actions: tuple[str, ...]
    requires_admin: bool = False
    handler: str = "placeholder"  # "sysinfo" | "about" | "placeholder"
    default_focused: bool = False


@dataclass(frozen=True)
class ToolGroup:
    id: str
    title: str
    icon: str
    columns: int
    items: tuple[ToolItem, ...]


TOOL_GROUPS: tuple[ToolGroup, ...] = (
    ToolGroup(
        id="system",
        title="Hệ thống",
        icon="group_system",
        columns=3,
        items=(
            ToolItem(
                id="sysinfo",
                label="Check thông tin má&y",
                icon="doc_info",
                description=(
                    "Kiểm tra nhanh cấu hình phần cứng, phiên bản Windows, BIOS/UEFI, "
                    "RAM, ổ đĩa và trạng thái hệ thống hiện tại."
                ),
                planned_actions=(
                    "Đọc thông tin CPU, RAM, Mainboard, BIOS/UEFI",
                    "Kiểm tra dung lượng & tình trạng phân vùng ổ đĩa",
                    "Hiển thị phiên bản Windows, kiến trúc & thời gian hoạt động",
                ),
                handler="sysinfo",
            ),
            ToolItem(
                id="win_setup",
                label="Thiết lập Windo&ws",
                icon="gear_purple",
                description=(
                    "Áp dụng nhanh các tinh chỉnh giao diện và hiệu năng Windows "
                    "an toàn, có thể khôi phục về mặc định."
                ),
                planned_actions=(
                    "Hiện phần mở rộng file & thư mục hệ thống cần thiết",
                    "Tùy chỉnh menu chuột phải Windows 11 / Taskbar",
                    "Cấu hình Power Plan, tắt hiệu ứng rườm rà",
                ),
                requires_admin=True,
            ),
            ToolItem(
                id="office_setup",
                label="Thiết lập &Office",
                icon="globe_blue",
                description=(
                    "Cấu hình các tùy chọn sử dụng Microsoft Office chuẩn văn phòng "
                    "và đồng bộ thiết lập cơ bản."
                ),
                planned_actions=(
                    "Thiết lập định dạng lưu mặc định (.docx, .xlsx, .pptx)",
                    "Tùy chỉnh ngôn ngữ hiển thị & kiểm tra chính tả",
                    "Kiểm tra phiên bản & kênh cập nhật Office",
                ),
            ),
            ToolItem(
                id="printer_setup",
                label="Thiết lập &Máy in",
                icon="printer",
                description=(
                    "Hỗ trợ cài đặt, kiểm tra máy in mặc định và xử lý các lỗi "
                    "chia sẻ máy in mạng thường gặp."
                ),
                planned_actions=(
                    "Khởi động lại dịch vụ Print Spooler & xóa hàng đợi kẹt",
                    "Mở nhanh trang quản lý Devices and Printers",
                    "Kiểm tra cấu hình chia sẻ máy in qua mạng LAN",
                ),
                requires_admin=True,
            ),
            ToolItem(
                id="bitlocker",
                label="Tắt &Bitlocker",
                icon="shield_lock",
                description=(
                    "Kiểm tra trạng thái mã hóa BitLocker của các ổ đĩa và hỗ trợ "
                    "giải mã/tắt BitLocker an toàn khi cần cài lại máy."
                ),
                planned_actions=(
                    "Quét trạng thái BitLocker trên toàn bộ phân vùng (manage-bde)",
                    "Hiển thị phần trăm mã hóa hiện tại",
                    "Tắt / giải mã ổ đĩa theo xác nhận của quản trị viên",
                ),
                requires_admin=True,
            ),
            ToolItem(
                id="license_manage",
                label="&Kích hoạt Win - Office",
                icon="key_gold",
                description=(
                    "Kiểm tra trạng thái bản quyền và kích hoạt hợp pháp bằng "
                    "Product Key chính hãng hoặc máy chủ KMS doanh nghiệp."
                ),
                planned_actions=(
                    "Kiểm tra trạng thái bản quyền hiện tại (slmgr / ospp)",
                    "Nhập Product Key bản quyền do người dùng cung cấp",
                    "Kết nối máy chủ KMS nội bộ hợp lệ (nếu dùng bản Enterprise)",
                ),
                requires_admin=True,
            ),
        ),
    ),
    ToolGroup(
        id="backup",
        title="Sao lưu - Khôi phục",
        icon="group_backup",
        columns=3,
        items=(
            ToolItem(
                id="backup_wifi",
                label="Sao lưu Wif&i",
                icon="wifi_dish",
                description=(
                    "Xuất danh sách cấu hình mạng Wi-Fi đã lưu (bao gồm hồ sơ kết nối) "
                    "và nhập lại nhanh sau khi cài đặt Windows."
                ),
                planned_actions=(
                    "Liệt kê toàn bộ Wi-Fi profile hiện có (netsh wlan)",
                    "Xuất ra thư mục sao lưu (.xml) do người dùng chọn",
                    "Hỗ trợ khôi phục lại toàn bộ profile từ file đã lưu",
                ),
                default_focused=True,
            ),
            ToolItem(
                id="backup_driver",
                label="Sao lưu &Driver",
                icon="monitor_driver",
                description=(
                    "Sao lưu toàn bộ driver thiết bị bên thứ ba đang hoạt động để "
                    "khôi phục nhanh sau khi cài mới Windows."
                ),
                planned_actions=(
                    "Xuất driver bằng pnputil / dism ra thư mục tùy chọn",
                    "Hiển thị tiến trình và số lượng gói driver đã xuất",
                    "Hỗ trợ cài lại driver từ thư mục sao lưu",
                ),
                requires_admin=True,
            ),
            ToolItem(
                id="backup_data",
                label="Sao lưu Dữ &liệu",
                icon="floppy_disk",
                description=(
                    "Sao lưu an toàn các thư mục dữ liệu cá nhân (Desktop, Documents, "
                    "Downloads, Pictures) sang ổ đĩa khác."
                ),
                planned_actions=(
                    "Chọn từng thư mục người dùng cần sao lưu & tính dung lượng",
                    "Sao chép giữ nguyên cấu trúc thư mục kèm thanh tiến trình",
                    "Ghi log đối chiếu file lỗi/bỏ qua nếu có",
                ),
            ),
            ToolItem(
                id="backup_zalo",
                label="Sao lưu &Zalo",
                icon="folder_yellow",
                description=(
                    "Tìm kiếm, sao lưu và khôi phục thư mục dữ liệu Zalo PC "
                    "trước hoặc sau khi cài lại hệ điều hành."
                ),
                planned_actions=(
                    "Tự động phát hiện vị trí lưu dữ liệu Zalo PC hiện tại",
                    "Kiểm tra tiến trình Zalo đang chạy trước khi sao chép",
                    "Sao lưu và khôi phục nguyên vẹn thư mục ZaloData",
                ),
            ),
            ToolItem(
                id="winpe_boot",
                label="Tạo WinP&E Boot",
                icon="gear_purple",
                description=(
                    "Hỗ trợ tạo USB cứu hộ WinPE chuẩn UEFI/Legacy phục vụ "
                    "cài đặt, sao lưu và khắc phục sự cố hệ thống."
                ),
                planned_actions=(
                    "Nhận diện ổ USB đang kết nối an toàn (tránh nhầm ổ cứng)",
                    "Tạo phân vùng boot chuẩn UEFI/MBR qua công cụ hợp lệ",
                    "Tích hợp trình khởi động từ bộ Windows ADK / ISO WinPE",
                ),
                requires_admin=True,
            ),
            ToolItem(
                id="fix_office",
                label="&Fix lỗi Word / Excel",
                icon="doc_scroll",
                description=(
                    "Khắc phục các lỗi thường gặp trên Word & Excel như mở file chậm, "
                    "lỗi Protected View, treo COM Add-in hoặc mất liên kết file."
                ),
                planned_actions=(
                    "Chạy chế độ Safe Mode để kiểm tra xung đột Add-in",
                    "Làm mới cấu hình Normal.dotm / registry template an toàn",
                    "Gọi trình Office Quick Repair / Online Repair chính thức",
                ),
            ),
        ),
    ),
    ToolGroup(
        id="install",
        title="Cài đặt",
        icon="group_install",
        columns=3,
        items=(
            ToolItem(
                id="install_software",
                label="Cài đặt phần &mềm",
                icon="tools_wrench",
                description=(
                    "Cài đặt hàng loạt các phần mềm miễn phí, mã nguồn mở và "
                    "tiện ích văn phòng phổ biến chỉ với một lần chọn."
                ),
                planned_actions=(
                    "Tích hợp danh sách phần mềm qua trình quản lý gói winget",
                    "Cho phép tick chọn nhiều ứng dụng cùng lúc (Unikey, 7-Zip, Chrome...)",
                    "Hiển thị tiến độ tải và cài đặt im lặng (silent install)",
                ),
            ),
            ToolItem(
                id="install_office",
                label="Cài đặt MS Off&ice",
                icon="briefcase",
                description=(
                    "Tải và cài đặt Microsoft Office chính thức thông qua "
                    "Office Deployment Tool (ODT) từ máy chủ Microsoft."
                ),
                planned_actions=(
                    "Chọn phiên bản & ứng dụng cần cài (Word, Excel, PowerPoint...)",
                    "Sinh file cấu hình configuration.xml chuẩn Microsoft ODT",
                    "Tải và cài đặt tự động đúng kiến trúc x64/x86",
                ),
                requires_admin=True,
            ),
            ToolItem(
                id="auto_windows",
                label="Cài Win &tự động",
                icon="sparkles",
                description=(
                    "Tạo file cấu hình cài đặt Windows tự động (autounattend.xml) "
                    "và hỗ trợ triển khai bộ cài Windows sạch."
                ),
                planned_actions=(
                    "Sinh file autounattend.xml tùy chỉnh tài khoản, múi giờ, ngôn ngữ",
                    "Tùy chọn bỏ qua các bước thiết lập OOBE rườm rà hợp lệ",
                    "Áp dụng bộ cài từ nguồn ISO/WIM chính thức",
                ),
                requires_admin=True,
            ),
            ToolItem(
                id="repo_avl",
                label="Kho &App AVL",
                icon="gift_box",
                description=(
                    "Danh sách các bộ cài phần mềm tuyển chọn (có thể tùy biến "
                    "nguồn lưu trữ nội bộ hoặc thư mục USB của kỹ thuật viên)."
                ),
                planned_actions=(
                    "Nạp danh mục ứng dụng từ file cấu hình JSON/YAML cục bộ",
                    "Kiểm tra checksum và khởi chạy bộ cài đặt nhanh",
                    "Cho phép tự thêm/sửa đường dẫn phần mềm cá nhân",
                ),
            ),
            ToolItem(
                id="repo_mh",
                label="Kho App &MH",
                icon="gift_box",
                description=(
                    "Danh sách phần mềm hỗ trợ kỹ thuật, công cụ portable và "
                    "tiện ích kiểm tra hệ thống mở rộng."
                ),
                planned_actions=(
                    "Quản lý danh mục công cụ portable theo nhóm chức năng",
                    "Tải hoặc khởi chạy trực tiếp từ thư mục công cụ",
                    "Hỗ trợ cập nhật danh sách gói từ nguồn hợp lệ",
                ),
            ),
            ToolItem(
                id="repo_iso",
                label="Kho ISO Window&s",
                icon="folder_yellow",
                description=(
                    "Truy cập nhanh các liên kết tải bộ cài ISO Windows chính thức "
                    "từ Microsoft và xác minh tính toàn vẹn tệp ISO."
                ),
                planned_actions=(
                    "Tổng hợp liên kết tải trực tiếp từ Microsoft Download Center",
                    "Kiểm tra mã băm SHA-256 của file ISO đã tải về",
                    "Gắn (Mount) file ISO để kiểm tra hoặc cài đặt",
                ),
            ),
        ),
    ),
    ToolGroup(
        id="other",
        title="Tiện ích khác",
        icon="group_other",
        columns=3,
        items=(
            ToolItem(
                id="cleanup",
                label="&Xóa rác máy tính",
                icon="trash_bin",
                description=(
                    "Dọn dẹp tệp tin tạm, bộ nhớ đệm cũ và thùng rác để giải phóng "
                    "dung lượng ổ đĩa hệ thống an toàn."
                ),
                planned_actions=(
                    "Quét trước dung lượng rác (%TEMP%, Windows Temp, Prefetch...)",
                    "Dọn dẹp bộ nhớ đệm Windows Update cũ an toàn (Disk Cleanup)",
                    "Hiển thị dung lượng đã giải phóng sau khi hoàn tất",
                ),
            ),
            ToolItem(
                id="file_manager",
                label="&Quản lý File / Folder",
                icon="eye_manage",
                description=(
                    "Các thao tác nhanh với tệp và thư mục: bật/tắt hiện file ẩn, "
                    "mở nhanh thư mục hệ thống hoặc kiểm tra khóa file."
                ),
                planned_actions=(
                    "Bật/tắt hiển thị tệp ẩn và phần mở rộng tệp trong Explorer",
                    "Mở nhanh AppData, ProgramData, Startup, Hosts...",
                    "Tính toán dung lượng thư mục chiếm nhiều bộ nhớ",
                ),
            ),
            ToolItem(
                id="win_update",
                label="Bật / Tắt &Update",
                icon="refresh_sync",
                description=(
                    "Kiểm tra trạng thái Windows Update, tạm hoãn cập nhật theo "
                    "tùy chọn chuẩn của Windows hoặc mở nhanh cài đặt cập nhật."
                ),
                planned_actions=(
                    "Xem trạng thái dịch vụ wuauserv & lịch sử cập nhật gần nhất",
                    "Tạm hoãn (Pause Updates) trong khoảng ngày cho phép",
                    "Mở nhanh trang Windows Update trong Settings",
                ),
                requires_admin=True,
            ),
            ToolItem(
                id="sku_license",
                label="&Nạp Sku Win/Office",
                icon="clipboard_sku",
                description=(
                    "Kiểm tra mã SKU hiện tại của Windows/Office và quản lý thông tin "
                    "kích hoạt/chứng chỉ bản quyền hợp pháp."
                ),
                planned_actions=(
                    "Truy vấn thông tin SKU & kênh phân phối (Retail/OEM/Volume)",
                    "Kiểm tra thông số chi tiết qua slmgr.vbs / ospp.vbs",
                    "Cập nhật key bản quyền hợp pháp tương ứng với đúng phiên bản",
                ),
                requires_admin=True,
            ),
            ToolItem(
                id="hardware_test",
                label="Che&ck - Test",
                icon="search_magnifier",
                description=(
                    "Bộ công cụ kiểm tra phần cứng cơ bản sau cài đặt: màn hình, "
                    "bàn phím, loa, micro, camera, pin và tình trạng ổ đĩa."
                ),
                planned_actions=(
                    "Kiểm tra điểm chết màn hình bằng bảng màu toàn màn hình",
                    "Kiểm tra phím bấm (Keyboard Tester) & âm thanh",
                    "Xuất báo cáo độ chai pin (powercfg /batteryreport)",
                ),
            ),
            ToolItem(
                id="win_defender",
                label="&Windows Defender",
                icon="shield_blue",
                description=(
                    "Kiểm tra trạng thái bảo vệ của Microsoft Defender và mở nhanh "
                    "trung tâm bảo mật Windows Security."
                ),
                planned_actions=(
                    "Kiểm tra trạng thái Real-time Protection & phiên bản định nghĩa virus",
                    "Cập nhật định nghĩa bảo mật mới nhất (MpCmdRun -SignatureUpdate)",
                    "Mở nhanh giao diện Windows Security (windowsdefender://)",
                ),
            ),
            ToolItem(
                id="disk_partition",
                label="&Phân vùng ổ cứng",
                icon="disk_cd",
                description=(
                    "Xem thông tin các ổ đĩa vật lý, chuẩn GPT/MBR và mở nhanh "
                    "công cụ quản lý phân vùng của Windows."
                ),
                planned_actions=(
                    "Liệt kê danh sách ổ đĩa vật lý, chuẩn phân vùng GPT/MBR",
                    "Hiển thị dung lượng trống & phân vùng EFI/Recovery",
                    "Mở nhanh Disk Management (diskmgmt.msc) hoặc hướng dẫn diskpart",
                ),
                requires_admin=True,
            ),
            ToolItem(
                id="driver_irst",
                label="Kho D&river IRST",
                icon="lightning",
                description=(
                    "Quản lý gói driver Intel Rapid Storage Technology (IRST/VMD) "
                    "giúp bộ cài Windows nhận diện ổ cứng NVMe trên laptop Intel Gen 11+."
                ),
                planned_actions=(
                    "Kiểm tra bộ điều khiển lưu trữ (Storage Controller) hiện có",
                    "Giải nén driver IRST/VMD đúng thế hệ CPU vào USB cài Win",
                    "Liên kết nguồn tải driver chính thức từ Intel / OEM",
                ),
            ),
            ToolItem(
                id="update_info",
                label="&Thông tin Update",
                icon="notepad_edit",
                description=(
                    "Xem phiên bản công cụ hiện tại, lịch sử các bản cập nhật "
                    "và thông tin giấy phép sử dụng."
                ),
                planned_actions=(
                    "Hiển thị nhật ký tính năng qua từng phiên bản",
                    "Kiểm tra trạng thái môi trường Python & các module phụ trợ",
                ),
                handler="about",
            ),
        ),
    ),
)
