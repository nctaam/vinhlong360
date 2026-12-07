export interface GuideSubTopic {
  title: string
  desc: string
  steps?: string[]
  tips?: string[]
}

export interface GuideTopic {
  icon: string
  title: string
  desc: string
  steps?: string[]
  subtopics?: GuideSubTopic[]
  tips?: string[]
  warnings?: string[]
  didYouKnow?: string
  seeAlso?: { href: string; label: string }[]
  link?: string
  linkLabel?: string
}

export interface GuideFAQ {
  q: string
  a: string
}

export interface GuideSection {
  id: string
  icon: string
  title: string
  intro: string
  topics: GuideTopic[]
  faqs?: GuideFAQ[]
}

export interface TroubleshootItem {
  symptom: string
  cause: string
  fix: string[]
}

export interface TroubleshootCategory {
  icon: string
  title: string
  items: TroubleshootItem[]
}

export const guideSections: GuideSection[] = [
  // ═══════════════════════════════════════════════════
  // 1. TÌM KIẾM & KHÁM PHÁ
  // ═══════════════════════════════════════════════════
  {
    id: 'tim-kiem',
    icon: 'search',
    title: 'Tìm kiếm & Khám phá',
    intro: 'Hệ thống tìm kiếm giúp bạn tra cứu địa điểm, sản phẩm, bài viết và người dùng nhanh chóng. Hỗ trợ gợi ý ngay khi gõ, tìm không dấu và lọc linh hoạt theo nhiều tiêu chí.',
    topics: [
      {
        icon: 'search',
        title: 'Thanh tìm kiếm',
        desc: 'Thanh tìm kiếm nằm trên thanh điều hướng ở mọi trang. Kết quả gợi ý hiện ngay khi bạn gõ mà không cần chờ nhấn Enter.',
        steps: [
          'Nhấn vào thanh tìm kiếm trên đầu trang (hoặc ô tìm kiếm lớn trên trang chủ)',
          'Gõ từ khóa — ví dụ: "bánh tráng", "chợ nổi", "homestay"',
          'Danh sách gợi ý hiện ngay bên dưới kèm biểu tượng và tên địa điểm',
          'Nhấn vào kết quả gợi ý để đi thẳng tới trang chi tiết',
          'Hoặc nhấn Enter để mở trang kết quả đầy đủ với bộ lọc',
        ],
        subtopics: [
          {
            title: 'Trang kết quả tìm kiếm',
            desc: 'Khi nhấn Enter, trang kết quả hiển thị đầy đủ các nhóm nội dung và bộ lọc.',
            steps: [
              'Kết quả được chia theo danh mục: Địa điểm, Sản phẩm, Bài viết cộng đồng, Người dùng',
              'Dùng nút lọc phía trên để thu hẹp theo loại hình (du lịch, ẩm thực, lưu trú, OCOP...)',
              'Dùng bộ lọc khu vực (3 vùng trước 7-2025: Vĩnh Long, Bến Tre, Trà Vinh) để giới hạn theo vùng',
              'Mỗi kết quả hiển thị kèm ảnh, tên, loại hình và mùa vụ (nếu có)',
            ],
          },
          {
            title: 'Tìm kiếm nhanh trên trang chủ',
            desc: 'Trang chủ có các lối tắt nhanh (Du lịch, Ẩm thực, Lưu trú, Bản đồ...) — nhấn vào để xem ngay theo chủ đề mà không cần gõ.',
          },
          {
            title: 'Gợi ý tra cứu mở rộng',
            desc: 'Khi cần thêm thông tin liên quan cho từ khóa vừa tìm, bạn có thể mở mục "Gợi ý mở rộng" ngay trên trang kết quả.',
          },
        ],
        tips: [
          'Gõ tiếng Việt không dấu cũng tìm được — ví dụ "vinh long" sẽ trả kết quả "Vĩnh Long".',
          'Tìm kiếm trên trang chủ và trên thanh điều hướng cho cùng kết quả.',
          'Phần "Tiếp tục nơi bạn dừng lại" trên trang tìm kiếm giúp quay lại nhanh những địa điểm đã xem.',
        ],
        didYouKnow: 'Hệ thống tìm kiếm tổng hợp từ 3 nguồn cùng lúc: cơ sở dữ liệu địa điểm, bài viết cộng đồng và trang cá nhân — chỉ trong 1 lần tìm.',
        seeAlso: [
          { href: '#cong-cu', label: 'Hỏi đáp nhanh' },
          { href: '#ban-do', label: 'Bản đồ' },
        ],
        link: '/tim-kiem',
        linkLabel: 'Mở trang tìm kiếm',
      },
      {
        icon: 'list',
        title: 'Duyệt theo danh mục',
        desc: 'Ngoài tìm kiếm, bạn có thể duyệt qua từng danh mục chuyên đề. Mỗi danh mục có bộ lọc và cách sắp xếp riêng.',
        subtopics: [
          {
            title: 'Du lịch & Trải nghiệm (/du-lich)',
            desc: 'Tất cả điểm tham quan, trải nghiệm, thiên nhiên, lịch sử, làng nghề. Lọc theo 8 loại hình và 12 tháng/mùa lũ.',
            steps: [
              'Truy cập /du-lich hoặc nhấn menu "Khám phá" → "Du lịch & trải nghiệm"',
              'Phần đầu trang hiển thị số liệu tổng hợp (tổng điểm, đang vào mùa)',
              'Cuộn xuống để xem mục nổi bật và danh sách các điểm đáng xem',
              'Dùng nút lọc: Tham quan, Trải nghiệm, Thiên nhiên, Lịch sử, Ẩm thực, Làng nghề, Lưu trú, Đặc sản',
              'Dùng nút chọn tháng (1–12) hoặc "Mùa lũ" để lọc theo mùa',
              'Nhấn "Xem thêm" ở cuối danh sách để tải thêm kết quả',
            ],
          },
          {
            title: 'Sản phẩm địa phương (/san-pham)',
            desc: 'Đặc sản, thủ công mỹ nghệ, nông sản theo mùa.',
            steps: [
              'Truy cập /san-pham',
              'Phần đầu trang hiển thị 3 chỉ số: tổng sản phẩm, số đạt OCOP, số đang vào mùa',
              'Bật nút "Chỉ OCOP" để chỉ xem sản phẩm đã được chứng nhận',
              'Lọc theo tháng để xem sản phẩm theo mùa',
            ],
          },
          {
            title: 'Sản phẩm OCOP (/ocop)',
            desc: 'Trang riêng cho sản phẩm đạt chứng nhận OCOP (Mỗi xã Một sản phẩm) với bộ lọc theo sao.',
            steps: [
              'Truy cập /ocop',
              'Lọc theo hạng sao: 3 sao, 4 sao, hoặc 5 sao',
              'Phần "Vinh danh" hiển thị riêng các sản phẩm 5 sao',
              'Lọc theo khu vực (3 vùng trước 7-2025: Vĩnh Long, Bến Tre, Trà Vinh)',
            ],
          },
          {
            title: 'Lễ hội & Sự kiện',
            desc: 'Lễ hội truyền thống theo mùa và sự kiện sắp diễn ra. Truy cập từ menu "Khám phá" → "Lễ hội truyền thống" hoặc "Sự kiện".',
          },
        ],
        tips: [
          'Mỗi danh mục có nút "Xem thêm" hoặc tự tải thêm khi cuộn — không giới hạn số lượng kết quả.',
          'Phần giới thiệu đầu mỗi danh mục giúp người mới nắm nhanh đặc trưng từng vùng.',
        ],
        didYouKnow: 'Trang Du lịch có mục giới thiệu nổi bật luân phiên các địa điểm đáng chú ý trong tỉnh.',
      },
      {
        icon: 'fruit',
        title: 'Đặc sản theo mùa',
        desc: 'Trang /theo-mua cho biết tháng hiện tại đang có gì hay, và cho phép xem bất kỳ tháng nào trong năm.',
        steps: [
          'Truy cập /theo-mua — mặc định hiển thị tháng hiện tại',
          'Nhấn vào bất kỳ nút tháng nào (1–12) trên thanh chọn tháng',
          'Mục "Cao điểm" hiển thị những sản phẩm và trải nghiệm đúng mùa nhất',
          'Cuộn xuống xem toàn bộ danh sách theo loại hình',
          'Nhãn mùa trên mỗi mục cho biết đây là "đúng mùa" hay "quanh năm"',
        ],
        tips: [
          'Biểu tượng và mô tả đầu trang tự động thay đổi theo mùa (Xuân, Hè, Thu, Đông, Mùa nước nổi).',
          'Trang này rất hữu ích khi bạn chưa biết đi đâu — chọn tháng dự kiến đi để xem gợi ý.',
        ],
        seeAlso: [{ href: '#lich-trinh', label: 'Tạo lịch trình từ gợi ý mùa' }],
        link: '/theo-mua',
        linkLabel: 'Xem theo mùa',
      },
      {
        icon: 'compass',
        title: 'Khám phá theo chủ đề',
        desc: 'Bộ sưu tập theo sở thích: Ẩm thực, Thiên nhiên, Văn hóa, Làng nghề, Mua sắm — mỗi chủ đề có phần giới thiệu ngắn và bộ lọc theo khu vực.',
        steps: [
          'Truy cập từ cuối trang hoặc trang chủ → phần "Khám phá"',
          'Chọn chủ đề quan tâm (ví dụ: /am-thuc hoặc /kham-pha/van-hoa)',
          'Đọc giới thiệu tổng quan về chủ đề',
          'Duyệt danh sách địa điểm/sản phẩm thuộc chủ đề, lọc theo khu vực',
        ],
        link: '/am-thuc',
        linkLabel: 'Thử khám phá Ẩm thực',
      },
    ],
    faqs: [
      { q: 'Tìm kiếm có hỗ trợ tiếng Anh không?', a: 'Hiện tại nội dung chủ yếu bằng tiếng Việt. Bạn có thể tìm bằng tên riêng tiếng Anh (như "homestay", "Cai Be") và hệ thống sẽ trả kết quả phù hợp.' },
      { q: 'Tại sao một số địa điểm không có ảnh?', a: 'Ảnh minh họa trên vinhlong360 luôn được ghi nhãn nguồn rõ ràng — chúng tôi không dùng ảnh kho có sẵn, không sao chép ảnh từ báo hay trang khác. Những địa điểm chưa có ảnh sẽ được để trống và bổ sung dần thay vì gắn ảnh không đúng nơi.' },
      { q: 'Kết quả tìm kiếm có bao gồm bài viết cộng đồng không?', a: 'Có. Trang kết quả đầy đủ (nhấn Enter) hiển thị cả bài viết, đánh giá từ cộng đồng và hồ sơ người dùng.' },
      { q: 'Có bao nhiêu địa điểm trên hệ thống?', a: 'Hiện có hơn 1.700 địa điểm và hơn 12.000 mối quan hệ liên kết, trải khắp tỉnh Vĩnh Long mới — tỉnh hợp nhất từ Vĩnh Long, Bến Tre và Trà Vinh cũ hồi tháng 7-2025. Dữ liệu liên tục được bổ sung.' },
    ],
  },

  // ═══════════════════════════════════════════════════
  // 2. BẢN ĐỒ TƯƠNG TÁC
  // ═══════════════════════════════════════════════════
  {
    id: 'ban-do',
    icon: 'map',
    title: 'Bản đồ tương tác',
    intro: 'Bản đồ hiển thị hơn 500 địa điểm trên bản đồ tương tác. Lọc theo loại, nhấn vào điểm đánh dấu để xem thông tin nhanh và dẫn tới trang chi tiết.',
    topics: [
      {
        icon: 'pin',
        title: 'Xem và điều hướng bản đồ',
        desc: 'Bản đồ tương tác hiển thị tiếng Việt đầy đủ. Bạn có thể kéo, phóng to, thu nhỏ và nhấn vào từng điểm để xem thông tin.',
        steps: [
          'Truy cập /ban-do hoặc nhấn menu "Khám phá" → "Bản đồ"',
          'Bản đồ hiển thị toàn tỉnh Vĩnh Long hợp nhất (3 vùng trước 7-2025)',
          'Kéo để di chuyển, cuộn chuột (hoặc chụm 2 ngón trên điện thoại) để phóng to, thu nhỏ',
          'Mỗi điểm đánh dấu có biểu tượng và màu riêng theo từng loại hình',
          'Nhấn vào điểm đánh dấu để mở khung thông tin nhanh',
          'Khung thông tin hiển thị tên, loại hình và nút "Xem chi tiết"',
          'Nhấn "Xem chi tiết" để mở trang đầy đủ của địa điểm',
        ],
        subtopics: [
          {
            title: 'Lọc theo loại hình',
            desc: 'Thanh nút lọc phía trên bản đồ cho phép bật/tắt từng loại địa điểm.',
            steps: [
              'Nhấn vào từng nút lọc để bật/tắt loại: Tham quan, Trải nghiệm, Thiên nhiên, Lịch sử, Ẩm thực, Làng nghề, Lưu trú, Đặc sản',
              'Có thể bật nhiều loại cùng lúc',
              'Số lượng kết quả cập nhật ngay khi thay đổi bộ lọc',
              'Tắt tất cả rồi bật lại loại cần xem để tập trung vào 1 loại',
            ],
          },
          {
            title: 'Gom nhóm điểm gần nhau',
            desc: 'Khi thu nhỏ bản đồ, các điểm gần nhau tự động gom thành cụm kèm số lượng điểm bên trong.',
            steps: [
              'Khi thấy hình tròn có số (ví dụ "12") — đó là cụm gồm 12 điểm',
              'Nhấn vào cụm để phóng to và tách các điểm ra',
              'Tiếp tục nhấn cho đến khi thấy từng điểm riêng lẻ',
            ],
          },
          {
            title: 'Xem vị trí cụ thể từ trang chi tiết',
            desc: 'Trên trang chi tiết địa điểm, nhấn nút "Xem trên bản đồ" — bản đồ sẽ mở và phóng tới đúng vị trí đó kèm khung thông tin.',
          },
        ],
        tips: [
          'Bản đồ phân màu theo từng loại hình nên rất dễ nhận biết khi thu nhỏ.',
          'Trên điện thoại, dùng 2 ngón để phóng to/thu nhỏ và 1 ngón để kéo.',
        ],
        didYouKnow: 'Bản đồ hỗ trợ trình đọc màn hình, giúp người dùng khiếm thị vẫn nhận được thông báo rõ ràng khi lọc hoặc chọn điểm.',
        seeAlso: [
          { href: '#lich-trinh', label: 'Xem tuyến đường trên bản đồ lịch trình' },
          { href: '#dia-diem', label: 'Xem chi tiết sau khi nhấn điểm' },
        ],
        link: '/ban-do',
        linkLabel: 'Mở bản đồ',
      },
    ],
    faqs: [
      { q: 'Bản đồ có chỉ đường không?', a: 'Bản đồ này hiển thị vị trí. Để xem lộ trình di chuyển, dùng tính năng Lịch trình — hệ thống tính quãng đường, thời gian giữa các điểm dừng và vẽ đường nối trên bản đồ.' },
      { q: 'Bản đồ có dùng khi mất mạng được không?', a: 'Không. Bản đồ cần kết nối internet để tải bản đồ nền và danh sách điểm đánh dấu.' },
      { q: 'Sao một số địa điểm không hiện trên bản đồ?', a: 'Địa điểm cần có tọa độ vị trí mới hiện trên bản đồ. Những địa điểm chưa có tọa độ chính xác sẽ chỉ hiển thị trong danh sách.' },
    ],
  },

  // ═══════════════════════════════════════════════════
  // 3. CHI TIẾT ĐỊA ĐIỂM
  // ═══════════════════════════════════════════════════
  {
    id: 'dia-diem',
    icon: 'clipboard-list',
    title: 'Chi tiết địa điểm',
    intro: 'Mỗi địa điểm có trang riêng với thông tin đầy đủ: ảnh, liên hệ, mùa vụ, bản đồ vị trí, đánh giá cộng đồng, và các địa điểm liên quan.',
    topics: [
      {
        icon: 'camera', title: 'Thư viện ảnh',
        desc: 'Ảnh bìa hiển thị ở đầu trang. Nhấn vào để xem toàn màn hình tất cả các ảnh của địa điểm.',
        steps: ['Nhấn vào ảnh bìa hoặc nút "X ảnh" để mở chế độ xem ảnh lớn', 'Nhấn phím mũi tên trái/phải (hoặc vuốt ngang trên điện thoại) để chuyển ảnh', 'Nhấn Esc hoặc nút Đóng để thoát', 'Ảnh hiển thị ở độ phân giải cao nhất có sẵn'],
        tips: ['Ảnh chỉ dùng nguồn bản quyền hợp lệ. Bạn có thể đóng góp ảnh bằng cách viết bài đánh giá kèm ảnh trong Cộng đồng.'],
      },
      {
        icon: 'phone', title: 'Thông tin liên hệ',
        desc: 'Phần đầu trang chi tiết hiển thị các thông tin thiết yếu để liên hệ và ghé thăm.',
        subtopics: [
          { title: 'Số điện thoại & Zalo', desc: 'Nhấn vào số điện thoại trên điện thoại để gọi trực tiếp. Nếu có Zalo, biểu tượng Zalo sẽ hiện bên cạnh.' },
          { title: 'Giờ mở cửa & Giá', desc: 'Nếu địa điểm có thông tin giờ mở cửa hoặc khoảng giá, chúng hiển thị ngay đầu bài. Giá mang tính tham khảo.' },
          { title: 'Bản đồ vị trí nhúng', desc: 'Bản đồ nhỏ hiển thị vị trí ngay trên trang. Nhấn "Xem trên bản đồ" để mở bản đồ lớn.' },
        ],
        warnings: ['Trang chỉ giới thiệu thông tin — không nhận đặt hàng hay đặt phòng trực tuyến. Vui lòng liên hệ trực tiếp cơ sở qua điện thoại hoặc Zalo.'],
      },
      {
        icon: 'calendar', title: 'Mùa vụ & Thời điểm',
        desc: 'Nhiều địa điểm và đặc sản có tính mùa. Trang chi tiết hiển thị bảng 12 tháng và gợi ý thời điểm phù hợp.',
        subtopics: [
          { title: 'Bảng 12 tháng', desc: 'Mỗi ô tháng có mã màu: xanh đậm = rộ nhất, xanh nhạt = có mùa, xám = trái mùa. Giúp bạn chọn thời điểm ghé thăm tốt nhất.' },
          { title: 'Nhãn mùa trên danh sách', desc: 'Trên các trang danh mục, mục địa điểm sẽ gắn nhãn "Đang mùa" nếu tháng hiện tại là tháng rộ nhất.' },
        ],
        seeAlso: [{ href: '#tim-kiem--đặc-sản-theo-mùa', label: 'Trang Theo mùa' }],
      },
      {
        icon: 'share', title: 'Địa điểm liên quan & Lân cận',
        desc: 'Cuối trang chi tiết hiển thị hai phần gợi ý.',
        subtopics: [
          { title: 'Địa điểm liên quan', desc: 'Các địa điểm có mối quan hệ — ví dụ: "Chợ nổi Trà Ôn" liên quan đến "Cù lao Mây" vì cùng tuyến tham quan.' },
          { title: 'Gần đây', desc: 'Các địa điểm khác trong cùng xã, phường hoặc trong bán kính gần — tiện để kết hợp khi đi.' },
        ],
      },
      {
        icon: 'heart', title: 'Lưu yêu thích',
        desc: 'Nhấn nút "Lưu" trên trang chi tiết để đánh dấu địa điểm bạn muốn ghé thăm.',
        steps: ['Nhấn nút Lưu trên trang chi tiết bất kỳ địa điểm nào', 'Địa điểm được lưu ngay trên trình duyệt (không cần đăng nhập)', 'Nếu đã đăng nhập, danh sách yêu thích tự động đồng bộ vào tài khoản để xem trên mọi thiết bị', 'Xem lại danh sách trong mục "Đã lưu"', 'Dùng danh sách này làm nguồn khi tạo lịch trình (mục "Đã lưu" trong trình tạo lịch trình)'],
        tips: ['Lưu yêu thích trước khi tạo lịch trình — bạn sẽ có sẵn danh sách để chọn nhanh.', 'Yêu thích hoạt động cả khi chưa đăng nhập (lưu trên trình duyệt). Khi đăng nhập, danh sách tự động gộp và đồng bộ vào tài khoản.'],
        didYouKnow: 'Sau khi nhấn Lưu, bạn có thể chuyển sang trang khác ngay mà dữ liệu vẫn được tự động đồng bộ vào tài khoản.',
        seeAlso: [{ href: '#lich-trinh', label: 'Tạo lịch trình từ yêu thích' }],
      },
      {
        icon: 'star', title: 'Đánh giá từ cộng đồng',
        desc: 'Phần cuối trang chi tiết hiển thị các bài đánh giá từ thành viên cộng đồng.',
        steps: ['Cuộn xuống phần "Đánh giá" trên trang chi tiết', 'Đọc đánh giá từ người đã đến — kèm ảnh thực tế', 'Nhấn "Viết đánh giá" để đóng góp (cần đăng nhập)', 'Chọn điểm số (1–5 sao), viết nhận xét, đính kèm ảnh nếu có'],
        seeAlso: [{ href: '#cong-dong', label: 'Viết bài & đánh giá trong Cộng đồng' }],
      },
    ],
    faqs: [
      { q: 'Làm sao báo thông tin sai trên trang chi tiết?', a: 'Nhấn nút "Báo sai" (biểu tượng cờ) ở cuối trang — mô tả ngắn gọn thông tin cần sửa. Đội ngũ quản trị sẽ xem xét.' },
      { q: 'Tại sao có địa điểm chưa có mô tả?', a: 'Hệ thống đang được bổ sung dần. Bạn có thể giúp bằng cách viết đánh giá kèm mô tả chi tiết trong cộng đồng.' },
      { q: 'Giá cả có chính xác không?', a: 'Giá mang tính tham khảo và có thể thay đổi. Luôn xác nhận trực tiếp với cơ sở trước khi đến.' },
    ],
  },

  // ═══════════════════════════════════════════════════
  // 4. LỊCH TRÌNH
  // ═══════════════════════════════════════════════════
  {
    id: 'lich-trinh',
    icon: 'route',
    title: 'Lịch trình',
    intro: 'Tạo lịch trình du lịch cá nhân hoặc duyệt lịch trình gợi ý sẵn có. Hệ thống tính quãng đường, thời gian di chuyển, và hiển thị trên bản đồ.',
    topics: [
      {
        icon: 'file-text', title: 'Duyệt lịch trình gợi ý',
        desc: 'Các lịch trình được biên soạn sẵn theo khu vực, phù hợp cho người lần đầu đến.',
        steps: ['Truy cập /lich-trinh', 'Phần đầu trang hiển thị số lượng lịch trình theo từng khu vực', 'Dùng bộ lọc: 3 vùng trước 7-2025 (Vĩnh Long, Bến Tre, Trà Vinh) hoặc Tất cả', 'Nhấn vào từng lịch trình để xem chi tiết: các điểm dừng, thời gian, quãng đường', 'Nhấn "Lưu" để lưu vào danh sách cá nhân'],
        subtopics: [
          { title: 'Lịch trình đã lưu', desc: 'Phần đầu trang hiển thị các lịch trình bạn đã lưu (tối đa 8 gần nhất). Nhấn để mở lại, hoặc "Bỏ lưu" để xóa khỏi danh sách. Nút "Xóa tất cả" cần xác nhận trước khi xóa.' },
        ],
        link: '/lich-trinh', linkLabel: 'Xem lịch trình gợi ý',
      },
      {
        icon: 'pencil', title: 'Tự tạo lịch trình',
        desc: 'Trình tạo lịch trình 3 bước cho phép bạn chọn điểm dừng, sắp xếp thứ tự, ghi chú và xem trên bản đồ.',
        steps: ['Truy cập /tao-lich-trinh hoặc nhấn "Tạo lịch trình" từ menu', 'Giao diện chia 2 phần: bên trái là danh sách địa điểm để chọn, bên phải là lịch trình đang tạo', 'Chọn mục "Tất cả" (tìm kiếm và lọc) hoặc "Đã lưu" (yêu thích)', 'Nhấn dấu "+" bên cạnh địa điểm để thêm vào lịch trình', 'Sắp xếp thứ tự bằng nút lên/xuống hoặc kéo thả', 'Thêm khung giờ (ví dụ "8:00–9:30") và ghi chú cho từng điểm dừng', 'Đặt tên cho lịch trình bằng cách nhấn vào tiêu đề ở đầu', 'Nhấn "Lưu" để lưu — lịch trình xuất hiện trong mục "Đã lưu" ở /lich-trinh'],
        subtopics: [
          { title: 'Chọn từ danh sách yêu thích', desc: 'Mục "Đã lưu" (bên trái trình tạo) hiển thị những địa điểm bạn đã lưu yêu thích. Đây là cách nhanh nhất để tạo lịch trình.', steps: ['Chuyển sang mục "Đã lưu" ở cột bên trái', 'Nhấn "+" để thêm từng địa điểm yêu thích vào lịch trình', 'Hoặc nhấn "Tạo từ danh sách yêu thích" trên trang /lich-trinh để tự động thêm tất cả'] },
          { title: 'Bản đồ tuyến đường', desc: 'Phía dưới lịch trình hiển thị bản đồ với đường nối giữa các điểm dừng. Bản đồ cập nhật tự động khi bạn thêm, xóa hoặc sắp xếp lại.' },
          { title: 'Thanh tiến trình 3 bước', desc: 'Trình tạo có 3 bước rõ ràng: Bước 1 (chọn điểm) → Bước 2 (sắp xếp & ghi chú) → Bước 3 (xem lại & lưu). Bạn có thể quay lại bước trước bất kỳ lúc nào.' },
        ],
        tips: ['Lưu yêu thích trước khi tạo lịch trình để chọn điểm nhanh hơn.', 'Lịch trình lưu trên trình duyệt. Đăng nhập để đồng bộ và xem trên thiết bị khác.'],
        didYouKnow: 'Hệ thống tính quãng đường theo đường bộ thực tế thay vì khoảng cách đường chim bay.',
        link: '/tao-lich-trinh', linkLabel: 'Mở trình tạo lịch trình',
      },
      {
        icon: 'car', title: 'Phương tiện & Khoảng cách',
        desc: 'Chọn phương tiện di chuyển để hệ thống tính quãng đường và thời gian phù hợp.',
        subtopics: [
          { title: 'Ba lựa chọn phương tiện', desc: 'Ô tô, Xe máy, hoặc Xuồng. Nhấn biểu tượng phương tiện trong trình tạo lịch trình để chuyển đổi. Tổng quãng đường và thời gian cập nhật ngay.' },
          { title: 'Khoảng cách giữa các điểm', desc: 'Khoảng cách giữa từng cặp điểm dừng liên tiếp hiển thị trên danh sách. Tổng quãng đường toàn tuyến ở cuối.' },
        ],
      },
      {
        icon: 'share', title: 'Chia sẻ & Công khai',
        desc: 'Lịch trình đã lưu có thể đặt chế độ công khai hoặc riêng tư.',
        steps: ['Mở lịch trình đã lưu', 'Nhấn nút "Chia sẻ" để sao chép liên kết hoặc chia sẻ nhanh trên điện thoại', 'Gửi liên kết cho bạn bè qua Zalo, Messenger hoặc mạng xã hội', 'Bật "Công khai" nếu muốn hiện trên trang /lich-trinh cho mọi người'],
      },
    ],
    faqs: [
      { q: 'Có giới hạn số điểm dừng trong lịch trình không?', a: 'Không giới hạn cứng khi tham khảo, tuy nhiên lịch trình 1-2 ngày thường nên chọn khoảng 5-10 điểm để di chuyển thoải mái.' },
      { q: 'Lịch trình có tính chi phí không?', a: 'Chưa. Hệ thống chỉ tính quãng đường và thời gian di chuyển. Chi phí ăn uống, vé tham quan tùy thuộc từng địa điểm.' },
      { q: 'Sao khoảng cách có thể chênh lệch nhẹ so với thực tế?', a: 'Hệ thống ước tính theo tuyến đường bộ chính nên có thể chênh lệch khi đi đường tắt hoặc qua phà. Khoảng cách mang tính tham khảo.' },
      { q: 'Lịch trình mất khi xóa lịch sử trình duyệt?', a: 'Có, nếu chưa đăng nhập. Khi đăng nhập, lịch trình được đồng bộ vào tài khoản và không mất khi xóa lịch sử trình duyệt.' },
    ],
  },

  // ═══════════════════════════════════════════════════
  // 5. CỘNG ĐỒNG
  // ═══════════════════════════════════════════════════
  {
    id: 'cong-dong',
    icon: 'users',
    title: 'Cộng đồng',
    intro: 'Không gian chia sẻ dành cho du khách và người dân địa phương: kể chuyện chuyến đi, đánh giá địa điểm, hỏi đáp và theo dõi nhau.',
    topics: [
      {
        icon: 'pencil', title: 'Viết bài',
        desc: 'Đăng bài chia sẻ, đánh giá, hỏi đáp, hoặc giới thiệu — mỗi loại có mục đích khác nhau.',
        steps: ['Truy cập /cong-dong và đăng nhập', 'Nhấn vào ô soạn bài ở đầu trang', 'Chọn loại bài: Chia sẻ, Đánh giá, Hỏi đáp, hoặc Giới thiệu', 'Viết nội dung (tối đa 500 ký tự, bộ đếm hiện ở góc)', 'Đính kèm ảnh: nhấn biểu tượng ảnh, chọn tối đa 5 ảnh', 'Gõ @ để gắn thẻ người dùng hoặc địa điểm (danh sách gợi ý sẽ hiện ra)', 'Nhấn "Đăng" để xuất bản'],
        subtopics: [
          { title: 'Loại bài viết & Điểm', desc: 'Chọn đúng loại để bài hiện đúng nơi và được tính điểm phù hợp.', steps: ['Chia sẻ: Kể chuyện, chia sẻ kinh nghiệm du lịch — 3 điểm/bài', 'Đánh giá: Nhận xét về địa điểm cụ thể, có điểm số 1-5 sao — 5 điểm/bài (10 bài đầu)', 'Hỏi đáp: Đặt câu hỏi cho cộng đồng — 2 điểm', 'Giới thiệu: Giới thiệu địa điểm mới, sản phẩm mới — 3 điểm'] },
          { title: 'Đính kèm ảnh', desc: 'Tối đa 5 ảnh/bài. Ảnh được tự động tối ưu dung lượng để tải nhanh mà vẫn rõ nét và hiển thị xem trước ngay khi chọn.', tips: ['Đánh giá kèm ảnh được cộng thêm điểm. Ảnh thực tế giúp người khác hình dung rõ hơn.'] },
          { title: 'Nhắc đến bằng ký tự @', desc: 'Gõ @ trong ô soạn để chọn nhanh người dùng hoặc địa điểm liên quan. Người được nhắc đến sẽ nhận thông báo.', steps: ['Gõ @ rồi tiếp tục gõ tên (ví dụ: @Nguyên, @Chợ Nổi)', 'Danh sách gợi ý hiện ra — nhấn để chọn', 'Người hoặc địa điểm được gắn thẻ sẽ trở thành liên kết bấm được trong bài'] },
        ],
        tips: ['Bài nháp tự động lưu mỗi 5 giây — nếu thoát trang rồi quay lại, nội dung vẫn còn.', 'Viết đánh giá mang nhiều điểm nhất (5 điểm/bài cho 10 bài đầu, giảm dần sau đó).'],
        didYouKnow: 'Điểm đóng góp sẽ giảm dần nếu chỉ đăng lặp lại một loại bài. Đa dạng hóa hoạt động (viết bài, đánh giá, gửi ảnh, khám phá) là cách tăng điểm nhanh nhất.',
      },
      {
        icon: 'heart', title: 'Tương tác với bài viết',
        desc: 'Thích, bình luận, lưu và chia sẻ lại các bài viết hữu ích.',
        subtopics: [
          { title: 'Thích (Yêu thích)', desc: 'Nhấn biểu tượng trái tim trên bài. Tác giả nhận thông báo. Mỗi lượt thích tính 1 điểm cho tác giả.' },
          { title: 'Bình luận', desc: 'Nhấn biểu tượng bình luận để mở khung bình luận. Gõ và nhấn Enter để gửi. Bình luận cũng hỗ trợ gắn thẻ bằng ký tự @.' },
          { title: 'Lưu bài', desc: 'Nhấn biểu tượng lưu để lưu bài viết hay và xem lại trong mục "Đã lưu" trên trang cộng đồng.' },
          { title: 'Chia sẻ lại', desc: 'Nhấn biểu tượng chia sẻ lại để đăng lại bài (kèm trích dẫn tác giả gốc) lên bảng tin.' },
        ],
      },
      {
        icon: 'file-text', title: 'Bảng tin và bộ lọc',
        desc: 'Bảng tin cộng đồng có nhiều mục và bộ lọc tiện tra cứu.',
        subtopics: [
          { title: 'Bốn mục bảng tin', desc: 'Mới nhất (tất cả bài mới), Nổi bật (bài nhiều tương tác), Đang theo dõi (bài từ người bạn theo dõi), Đã lưu (bài bạn đã lưu).' },
          { title: 'Lọc theo loại bài', desc: 'Các nút lọc bên dưới: Tất cả, Chia sẻ, Đánh giá, Hỏi đáp, Giới thiệu.' },
          { title: 'Lọc theo chủ đề (#)', desc: 'Cột bên phải hiển thị các chủ đề nổi bật — nhấn vào từ khóa có dấu # (ví dụ: #ChợNổi, #MùaLũ) để lọc bài liên quan.' },
          { title: 'Tìm kiếm trong cộng đồng', desc: 'Ô tìm kiếm trên trang cộng đồng tìm trong nội dung bài viết, không chỉ tiêu đề.' },
        ],
      },
      {
        icon: 'user', title: 'Theo dõi người dùng',
        desc: 'Theo dõi thành viên khác để xem bài mới trong mục "Đang theo dõi".',
        steps: ['Nhấn nút "Theo dõi" ở cột gợi ý bên phải hoặc trên trang cá nhân của họ', 'Bài viết mới của họ sẽ hiện trong mục "Đang theo dõi"', 'Bỏ theo dõi: nhấn lại nút hoặc vào trang cá nhân'],
        subtopics: [{ title: 'Gợi ý theo dõi', desc: 'Cột bên phải hiển thị mục "Gợi ý theo dõi" gồm những thành viên tích cực mà bạn chưa theo dõi.' }],
      },
      {
        icon: 'award', title: 'Bảng xếp hạng & Cấp bậc',
        desc: 'Hệ thống điểm danh tiếng và cấp bậc khuyến khích đóng góp chất lượng.',
        subtopics: [
          { title: 'Bảng xếp hạng (/bang-xep-hang)', desc: 'Top thành viên theo điểm danh tiếng. Top 3 được vinh danh huy chương vàng (hạng Nhất) / bạc (hạng Nhì) / đồng (hạng Ba). Nhấn vào tên để xem hồ sơ.' },
          { title: 'Bốn cấp bậc', desc: 'Cấp 1: Người mới (0-19 điểm), Cấp 2: Người đóng góp (20-79), Cấp 3: Đóng góp tích cực (80-199), Cấp 4: Đại sứ (200+). Cấp hiện bên cạnh tên trên mọi bài viết.' },
          { title: 'Huy hiệu thành tích', desc: 'Huy hiệu đặc biệt cho thành tựu: Nhà đánh giá (25+ đánh giá), Nhiếp ảnh gia (20+ ảnh), Hướng dẫn viên (5+ câu trả lời hay)...' },
        ],
        link: '/huong-dan-thanh-vien', linkLabel: 'Xem chi tiết cấp bậc & điểm',
      },
    ],
    faqs: [
      { q: 'Bài viết có bị kiểm duyệt không?', a: 'Có. Hệ thống tự động lọc nội dung vi phạm (tin rác, quảng cáo, ngôn ngữ không phù hợp). Ban quản trị cũng xem xét bài được báo cáo. Bài vi phạm có thể bị ẩn.' },
      { q: 'Có xóa được bài đã đăng không?', a: 'Có. Nhấn nút tùy chọn (...) trên bài viết của mình → "Xóa". Bài đã xóa không thể khôi phục.' },
      { q: 'Tại sao điểm không tăng khi đăng nhiều?', a: 'Điểm giảm dần theo số lượng cùng loại để khuyến khích chất lượng. Để tăng nhanh: đa dạng hóa hoạt động như viết đánh giá, đăng ảnh, khám phá địa điểm mới và trả lời câu hỏi.' },
      { q: 'Làm sao chặn người dùng gây phiền?', a: 'Vào trang hồ sơ người đó → nhấn "Chặn". Người bị chặn không xem được bài bạn, không bình luận, không theo dõi. Bạn cũng sẽ không thấy bài của họ.' },
      { q: 'Bao lâu thì lên cấp "Đại sứ"?', a: 'Cần 200 điểm. Nếu đa dạng đóng góp (đánh giá + chia sẻ + ảnh + khám phá), trung bình 2-3 tháng hoạt động thường xuyên.' },
    ],
  },

  // ═══════════════════════════════════════════════════
  // 6. TÀI KHOẢN & CÀI ĐẶT
  // ═══════════════════════════════════════════════════
  {
    id: 'tai-khoan',
    icon: 'user',
    title: 'Tài khoản & Cài đặt',
    intro: 'Đăng ký bằng số điện thoại, quản lý hồ sơ, bảo mật, thông báo, và quyền riêng tư — tất cả trong trang Cài đặt.',
    topics: [
      {
        icon: 'sliders', title: 'Đăng ký & Đăng nhập',
        desc: 'Dùng số điện thoại và mã xác nhận OTP — không cần email, an toàn và nhanh chóng.',
        steps: ['Nhấn "Đăng nhập" ở góc phải thanh điều hướng', 'Cửa sổ đăng nhập mở ra — nhập số điện thoại (10 số, bắt đầu bằng 0)', 'Nhấn "Gửi mã" — hệ thống gửi mã xác nhận 6 số qua tin nhắn SMS', 'Nhập mã OTP vào 6 ô và nhấn "Xác nhận"', 'Lần đầu: hệ thống tự tạo tài khoản mới. Bạn có thể đặt mật khẩu (hoặc bỏ qua)', 'Lần sau: nhập số điện thoại → OTP → đăng nhập ngay (hoặc dùng mật khẩu nếu đã đặt)'],
        subtopics: [
          { title: 'Đăng nhập bằng mật khẩu', desc: 'Nếu đã đặt mật khẩu, trên cửa sổ đăng nhập nhấn "Dùng mật khẩu" → nhập số điện thoại và mật khẩu → đăng nhập ngay không cần chờ mã OTP.' },
          { title: 'Quên mật khẩu', desc: 'Dùng OTP để đăng nhập (luôn có sẵn), sau đó vào Cài đặt → Bảo mật để đặt lại mật khẩu.' },
        ],
        tips: ['OTP có hiệu lực 5 phút. Nếu không nhận được, kiểm tra tin nhắn SMS hoặc thử lại sau 60 giây.', 'Không cần đăng ký riêng — lần đầu nhập số điện thoại chưa có tài khoản, hệ thống tự tạo.'],
      },
      {
        icon: 'image', title: 'Hồ sơ cá nhân',
        desc: 'Cập nhật tên, ảnh đại diện, ảnh bìa và tiểu sử trong trang Cài đặt.',
        steps: ['Nhấn ảnh đại diện hoặc tên ở góc phải trên → chọn "Cài đặt" (hoặc vào /cai-dat)', 'Mục "Hồ sơ" mở mặc định', 'Nhấn vào ảnh đại diện để tải ảnh mới (JPEG/PNG/WebP, tự động điều chỉnh kích thước)', 'Nhấn vào ảnh bìa để thay đổi', 'Sửa tên hiển thị và tiểu sử → nhấn "Lưu"'],
        subtopics: [
          { title: 'Trang hồ sơ công khai', desc: 'Trang /nguoi-dung/[id] hiển thị hồ sơ công khai: ảnh bìa, ảnh đại diện, tên, cấp bậc, số bài viết, số người theo dõi và danh sách bài viết.' },
          { title: 'Thanh tiến trình hồ sơ', desc: 'Trên trang hồ sơ của bạn, thanh tiến trình cho biết mức độ hoàn thiện (tên + ảnh đại diện + tiểu sử + 1 bài viết + 1 đánh giá = 20% mỗi mục).' },
        ],
        link: '/cai-dat', linkLabel: 'Mở Cài đặt',
      },
      {
        icon: 'shield-check', title: 'Bảo mật',
        desc: 'Quản lý mật khẩu, phiên đăng nhập và lịch sử đăng nhập trong mục "Bảo mật" của trang Cài đặt.',
        subtopics: [
          { title: 'Đặt/đổi mật khẩu', desc: 'Nếu chưa có mật khẩu, nhấn "Đặt mật khẩu". Nếu đã có, nhập mật khẩu cũ → mật khẩu mới → xác nhận.' },
          { title: 'Quản lý phiên đăng nhập', desc: 'Danh sách tất cả thiết bị đang đăng nhập. Mỗi dòng hiện: thiết bị, địa chỉ IP, thời gian. Phiên hiện tại có nhãn "Hiện tại".', steps: ['Xem danh sách phiên trong mục Bảo mật', 'Nhấn "Thu hồi" bên cạnh phiên lạ để đăng xuất thiết bị đó'], tips: ['Kiểm tra phiên thường xuyên nếu bạn đăng nhập trên máy công cộng.'] },
          { title: 'Lịch sử đăng nhập', desc: 'Bảng ghi lại mọi lần đăng nhập (thành công/thất bại), thời gian, địa chỉ IP, phương thức (OTP/mật khẩu). Giúp phát hiện đăng nhập trái phép.' },
        ],
      },
      {
        icon: 'bell', title: 'Thông báo',
        desc: 'Xem thông báo hoạt động và tùy chỉnh loại thông báo muốn nhận.',
        subtopics: [
          { title: 'Chuông thông báo trên thanh điều hướng', desc: 'Biểu tượng thông báo ở góc trên hiện chấm đỏ khi có thông báo chưa đọc. Nhấn để xem nhanh 5 thông báo gần nhất.' },
          { title: 'Trang thông báo (/thong-bao)', desc: 'Xem tất cả thông báo. Lọc theo loại: Tất cả, Thích, Bình luận, Theo dõi, Nhắc đến. Thông báo nhóm: "A và 4 người khác đã thích bài viết". Nhấn "Đọc tất cả" để đánh dấu đã đọc.' },
          { title: 'Tùy chỉnh (/cai-dat → Thông báo)', desc: 'Bật/tắt từng loại thông báo: Thích, Bình luận, Nhắc đến, Theo dõi mới. Loại bị tắt sẽ không tạo thông báo nữa.' },
        ],
        link: '/thong-bao', linkLabel: 'Xem thông báo',
      },
      {
        icon: 'eye-off', title: 'Vô hiệu hóa tài khoản',
        desc: 'Tạm ngừng sử dụng mà không mất dữ liệu.',
        steps: ['Vào /cai-dat → mục "Bảo mật" → cuộn xuống phần "Vùng nguy hiểm"', 'Nhấn "Vô hiệu hóa tài khoản"', 'Tài khoản ẩn khỏi cộng đồng, bài viết vẫn giữ, phiên đăng nhập bị thu hồi', 'Khi muốn quay lại: đăng nhập bằng OTP — tài khoản tự động kích hoạt lại'],
        warnings: ['Vô hiệu hóa khác với xóa. Vô hiệu hóa là tạm ẩn và có thể kích hoạt lại bất kỳ lúc nào.'],
      },
    ],
    faqs: [
      { q: 'Dùng email đăng ký được không?', a: 'Không. Hiện tại chỉ hỗ trợ số điện thoại + OTP. Phù hợp với thói quen người dùng Việt Nam.' },
      { q: 'Đăng nhập trên nhiều thiết bị được không?', a: 'Được. Mỗi thiết bị tạo một phiên riêng. Xem và thu hồi trong Cài đặt → Bảo mật.' },
      { q: 'Quên số điện thoại đã đăng ký thì sao?', a: 'Liên hệ quản trị qua trang Liên hệ để được hỗ trợ xác minh và khôi phục tài khoản.' },
      { q: 'Tài khoản có bị xóa tự động nếu không dùng lâu không?', a: 'Không. Tài khoản tồn tại vĩnh viễn trừ khi bạn chủ động xóa.' },
    ],
  },

  // ═══════════════════════════════════════════════════
  // 7. CÔNG CỤ TIỆN ÍCH
  // ═══════════════════════════════════════════════════
  {
    id: 'cong-cu',
    icon: 'settings',
    title: 'Công cụ tiện ích',
    intro: 'Các tính năng bổ trợ giúp trải nghiệm mượt mà hơn: sổ tay hỏi đáp, chế độ tối, lưu yêu thích, chia sẻ, tuyến đường gợi ý.',
    topics: [
      {
        icon: 'message', title: 'Hỏi đáp trực tiếp',
        desc: 'Hộp thoại tra cứu nhanh về du lịch, ẩm thực, văn hóa tỉnh Vĩnh Long.',
        steps: ['Nhấn nút Hỏi đáp ở góc phải dưới màn hình (hiện trên mọi trang)', 'Cửa sổ hội thoại mở ra với gợi ý câu hỏi theo trang bạn đang xem', 'Gõ câu hỏi và nhấn Enter hoặc nút gửi', 'Câu trả lời hiển thị trực tiếp', 'Nhấn nút dừng nếu muốn ngắt giữa chừng', 'Nhấn nút đóng hoặc phím Esc để đóng'],
        subtopics: [
          { title: 'Gợi ý theo ngữ cảnh', desc: 'Khi đang ở trang "Chợ nổi Trà Ôn", gợi ý sẽ là: "Nên đi chợ nổi lúc mấy giờ?", "Có gì ăn ở đây?". Nhấn vào gợi ý để hỏi nhanh mà không cần gõ.' },
          { title: 'Ví dụ câu hỏi hay', desc: '"Đi Vĩnh Long 2 ngày nên đi đâu?", "Món gì ngon ở vùng Bến Tre (cũ)?", "Mùa nước nổi có gì thú vị?", "So sánh homestay ở Cù lao An Bình", "Quà mang về từ vùng Trà Vinh (cũ)".' },
          { title: 'Giới hạn', desc: 'Trợ lý trả lời dựa trên dữ liệu trong hệ thống, không có thông tin giá vé theo thời gian thực, tình trạng phòng trống hay thời tiết hiện tại.' },
        ],
        tips: ['Hỏi cụ thể sẽ nhận được câu trả lời sát hơn, ví dụ "Ăn gì ở trung tâm Vĩnh Long buổi tối" thay vì chỉ gõ "ăn gì".'],
        didYouKnow: 'Gợi ý câu hỏi tự động thay đổi theo trang bạn đang xem để phù hợp nhất với nội dung hiện tại.',
      },
      {
        icon: 'moon', title: 'Chế độ sáng / tối',
        desc: 'Chuyển đổi giữa giao diện sáng và tối, tự động ghi nhớ lựa chọn của bạn.',
        steps: ['Nhấn nút chuyển đổi Sáng/Tối trên thanh điều hướng (bên trái nút Đăng nhập)', 'Giao diện chuyển đổi ngay lập tức trên toàn trang', 'Lựa chọn được lưu tự động cho những lần truy cập sau'],
        tips: ['Chế độ tối giúp giảm mỏi mắt khi xem vào buổi tối.'],
      },
      {
        icon: 'share', title: 'Chia sẻ trang',
        desc: 'Chia sẻ bất kỳ trang nào kèm ảnh và mô tả xem trước khi dán liên kết vào Zalo hoặc Facebook.',
        subtopics: [
          { title: 'Chia sẻ địa điểm', desc: 'Trên trang chi tiết, nhấn nút "Chia sẻ" để sao chép liên kết hoặc chia sẻ nhanh trên điện thoại.' },
          { title: 'Chia sẻ lịch trình', desc: 'Lịch trình công khai có đường dẫn riêng — gửi cho bạn bè để họ xem và tham khảo.' },
          { title: 'Thêm vào màn hình chính', desc: 'Trên điện thoại: mở menu trình duyệt → chọn "Thêm vào màn hình chính" để mở nhanh vinhlong360 như một ứng dụng.' },
        ],
      },
      {
        icon: 'map', title: 'Tuyến đường gợi ý',
        desc: 'Các tuyến du lịch biên soạn sẵn — phù hợp cho người đi tự túc bằng xe máy hoặc ô tô.',
        steps: ['Truy cập /tuyen-duong', 'Lọc theo khu vực (3 vùng trước 7-2025: Vĩnh Long, Bến Tre, Trà Vinh)', 'Mỗi tuyến gồm tên, thời gian, quãng đường và danh sách điểm dừng', 'Đọc lưu ý di chuyển ở cuối mỗi tuyến', 'Nhấn vào điểm dừng để xem chi tiết hoặc mở trên bản đồ'],
        tips: ['Tuyến đường mang tính gợi ý — bạn có thể thêm hoặc bớt điểm dừng bằng cách tự tạo lịch trình riêng.'],
        seeAlso: [{ href: '#lich-trinh', label: 'Tạo lịch trình tùy chỉnh' }],
        link: '/tuyen-duong', linkLabel: 'Xem tuyến đường',
      },
      {
        icon: 'arrow-up', title: 'Cuộn lên đầu trang',
        desc: 'Khi cuộn xuống xa, nút mũi tên lên hiện ở góc phải dưới. Nhấn để cuộn mượt về đầu trang. Nút tự ẩn khi bạn ở đầu trang.',
      },
      {
        icon: 'award', title: 'Hướng dẫn nhanh cho người mới',
        desc: 'Lần đầu truy cập, hệ thống hiển thị bảng giới thiệu ngắn các tính năng chính. Bảng này chỉ hiện 1 lần — sau đó bạn luôn có thể xem lại tại trang hướng dẫn này.',
      },
    ],
    faqs: [
      { q: 'Hội thoại hỏi đáp có lưu lịch sử không?', a: 'Lịch sử hỏi đáp giữ trong phiên trình duyệt hiện tại. Khi đóng tab hoặc tải lại trang, phiên làm việc sẽ tự làm mới.' },
      { q: 'Có ứng dụng di động không?', a: 'Chưa có ứng dụng riêng. Bạn có thể dùng trực tiếp trên trình duyệt điện thoại và chọn "Thêm vào màn hình chính" để mở nhanh.' },
      { q: 'Thông tin hỏi đáp có đảm bảo chính xác tuyệt đối không?', a: 'Thông tin được đối chiếu từ cơ sở dữ liệu địa phương. Tuy nhiên giá cả hoặc giờ mở cửa dịp lễ có thể thay đổi — bạn nên xác nhận trực tiếp với cơ sở trước khi đến.' },
    ],
  },

  // ═══════════════════════════════════════════════════
  // 8. THÔNG TIN HÀNH CHÍNH
  // ═══════════════════════════════════════════════════
  {
    id: 'danh-ba',
    icon: 'landmark',
    title: 'Thông tin hành chính',
    intro: 'Tra cứu thông tin liên hệ cơ quan hành chính, trang xã/phường, và các khu vực trong vùng.',
    topics: [
      {
        icon: 'book', title: 'Danh bạ hành chính',
        desc: 'Thông tin liên hệ UBND xã, phường: địa chỉ, số điện thoại, email, website.',
        steps: ['Truy cập /danh-ba', 'Chọn khu vực: Vĩnh Long, Bến Tre, hoặc Trà Vinh (trước 7-2025)', 'Chọn xã, phường từ danh sách chọn', 'Xem thông tin liên hệ: địa chỉ, số điện thoại (nhấn để gọi), email, website', 'Nhấn "Xem trên bản đồ" để mở vị trí'],
        subtopics: [{ title: 'Báo thông tin sai', desc: 'Nếu phát hiện số điện thoại hoặc địa chỉ sai — nhấn "Báo sai" để gửi yêu cầu cập nhật.' }],
        warnings: ['Thông tin có thể thay đổi sau khi sáp nhập đơn vị hành chính. Xác nhận trực tiếp nếu cần.'],
        link: '/danh-ba', linkLabel: 'Mở danh bạ',
      },
      {
        icon: 'building', title: 'Trang xã/phường',
        desc: 'Mỗi xã, phường có trang riêng với tóm tắt, sản phẩm nổi bật, địa điểm và thông tin liên hệ.',
        subtopics: [
          { title: 'Cách truy cập', desc: 'Từ thanh đường dẫn đầu trang chi tiết (ví dụ: Vĩnh Long > Long Hồ > Phú Quới), nhấn vào tên xã, phường hoặc mở từ danh bạ.' },
          { title: 'Nội dung trang xã, phường', desc: 'Gồm: tóm tắt giới thiệu, danh sách địa điểm thuộc xã, sản phẩm địa phương, thông tin liên hệ UBND và liên kết bản đồ.' },
        ],
      },
      {
        icon: 'map', title: 'Ba khu vực',
        desc: 'Duyệt theo 3 vùng chính trước 7-2025: Vĩnh Long (vùng Đất Cam), Bến Tre (xứ Dừa Bến Tre), Trà Vinh (miền Chùa Tháp Trà Vinh).',
        steps: ['Nhấn vào khu vực ở cuối trang hoặc truy cập /khu-vuc/vinh-long, /khu-vuc/ben-tre, /khu-vuc/tra-vinh', 'Xem tổng quan, địa điểm nổi bật, đặc sản riêng của vùng', 'Lọc danh sách theo loại hình hoặc mùa'],
      },
    ],
    faqs: [
      { q: 'Danh bạ có cập nhật theo sáp nhập hành chính không?', a: 'Hệ thống cập nhật theo thông tin mới nhất. Trong giai đoạn chuyển tiếp, một số thông tin có thể chưa kịp cập nhật.' },
      { q: 'Có danh bạ bệnh viện, trường học không?', a: 'Hiện tại chỉ có danh bạ cơ quan hành chính (UBND). Các loại danh bạ khác có thể được bổ sung trong tương lai.' },
    ],
  },
]

export const guideTroubleshooting: TroubleshootCategory[] = [
  {
    icon: 'shield-check', title: 'Đăng nhập & Tài khoản',
    items: [
      { symptom: 'Không nhận được mã OTP', cause: 'Tin nhắn SMS bị chặn bởi nhà mạng hoặc số điện thoại nhập sai.', fix: ['Kiểm tra lại số điện thoại (10 số, bắt đầu bằng 0)', 'Chờ 60 giây rồi nhấn "Gửi lại mã"', 'Kiểm tra tin nhắn SMS (không phải tin rác)', 'Nếu vẫn không nhận được, thử số điện thoại khác hoặc liên hệ hỗ trợ'] },
      { symptom: 'Đăng nhập bằng mật khẩu bị sai', cause: 'Nhập sai mật khẩu hoặc chưa từng đặt mật khẩu.', fix: ['Dùng OTP để đăng nhập thay thế', 'Sau khi vào, đặt lại mật khẩu trong Cài đặt → Bảo mật'] },
      { symptom: 'Bị đăng xuất bất ngờ', cause: 'Phiên hết hạn hoặc bị thu hồi từ thiết bị khác.', fix: ['Đăng nhập lại bằng OTP hoặc mật khẩu', 'Kiểm tra mục "Phiên đăng nhập" trong Cài đặt để phát hiện truy cập lạ'] },
    ],
  },
  {
    icon: 'map', title: 'Bản đồ & Hiển thị',
    items: [
      { symptom: 'Bản đồ trắng hoặc không tải', cause: 'Kết nối internet yếu hoặc trình duyệt quá cũ.', fix: ['Kiểm tra kết nối internet', 'Tải lại trang (Ctrl+R hoặc kéo xuống trên điện thoại)', 'Dùng trình duyệt mới (Chrome, Firefox, Safari, Edge phiên bản mới nhất)', 'Tắt VPN nếu đang bật — một số VPN chặn bản đồ nền'] },
      { symptom: 'Không thấy địa điểm trên bản đồ', cause: 'Địa điểm chưa có tọa độ hoặc đang bị ẩn bởi bộ lọc.', fix: ['Kiểm tra thanh lọc phía trên bản đồ — đảm bảo loại hình đang bật', 'Phóng to khu vực — điểm có thể đang nằm trong cụm điểm gần nhau', 'Địa điểm chưa có tọa độ chỉ hiện trong danh sách, không hiện trên bản đồ'] },
    ],
  },
  {
    icon: 'pencil', title: 'Cộng đồng & Bài viết',
    items: [
      { symptom: 'Không đăng được bài', cause: 'Chưa đăng nhập, bài trống, hoặc vượt 500 ký tự.', fix: ['Đảm bảo đã đăng nhập (nút "Đăng nhập" biến mất khi đã đăng)', 'Kiểm tra bộ đếm ký tự — tối đa 500', 'Nếu đăng ảnh, đợi ảnh tải xong rồi mới nhấn "Đăng"'] },
      { symptom: 'Bài viết bị ẩn sau khi đăng', cause: 'Hệ thống kiểm duyệt phát hiện nội dung vi phạm.', fix: ['Kiểm tra nội dung có từ ngữ không phù hợp', 'Bài quảng cáo thương mại có thể bị ẩn', 'Liên hệ quản trị nếu cho rằng bài bị ẩn nhầm'] },
      { symptom: 'Không tải ảnh lên được', cause: 'Tệp quá lớn hoặc định dạng không hỗ trợ.', fix: ['Dùng ảnh JPEG, PNG hoặc WebP', 'Ảnh được tự động nén — nếu vẫn lỗi, thử ảnh nhỏ hơn 10MB', 'Kiểm tra kết nối internet ổn định khi tải ảnh'] },
    ],
  },
  {
    icon: 'sliders', title: 'Hiển thị & Trình duyệt',
    items: [
      { symptom: 'Trang hiển thị lỗi hoặc lệch bố cục', cause: 'Trình duyệt cũ hoặc dữ liệu lưu tạm bị lỗi.', fix: ['Tải lại toàn bộ trang: Ctrl+Shift+R (máy tính) hoặc kéo xuống giữ (điện thoại)', 'Xóa bộ nhớ đệm trình duyệt cho vinhlong360.vn', 'Cập nhật trình duyệt lên phiên bản mới nhất'] },
      { symptom: 'Chế độ tối không được lưu', cause: 'Trình duyệt chặn bộ nhớ cục bộ hoặc đang ở chế độ ẩn danh.', fix: ['Kiểm tra xem có đang ở chế độ duyệt ẩn danh không', 'Cho phép lưu dữ liệu trang web cho vinhlong360.vn trong cài đặt trình duyệt'] },
      { symptom: 'Danh sách yêu thích biến mất', cause: 'Xóa lịch sử trình duyệt hoặc dùng thiết bị khác khi chưa đăng nhập.', fix: ['Đăng nhập tài khoản để đồng bộ danh sách yêu thích', 'Danh sách đã đồng bộ vào tài khoản không bị mất khi xóa lịch sử trình duyệt'] },
    ],
  },
]


const CORE_GUIDE_FAQS: GuideFAQ[] = guideSections.flatMap(s => s.faqs ?? [])

export function getCoreGuideFaqs(): Array<{ q: string; a: string }> {
  return [...CORE_GUIDE_FAQS]
}
