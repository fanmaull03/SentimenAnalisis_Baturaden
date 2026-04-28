ASPECTS = {
    'fasilitas': {
        'display_name': '🏢 Fasilitas',
        'description': 'Toilet, parkir, warung, musholla, dll',
        'keywords': [
            'toilet', 'kamar mandi', 'parkir', 'tempat parkir',
            'warung', 'warung makan', 'warung teh', 'kafe',
            'musholla', 'tempat wudu', 'tempat istirahat',
            'taman bermain', 'bangku', 'meja', 'fasilitas',
            'lengkap', 'tersedia', 'ada'
        ]
    },

    'pemandangan': {
        'display_name': '🏞️ Pemandangan/Alam',
        'description': 'Keindahan alam, air terjun, kesejukan, dll',
        'keywords': [
            'indah', 'bagus', 'cantik', 'asri', 'hijau',
            'air terjun', 'air jernih', 'alam', 'pemandangan',
            'view', 'kesejukan', 'sejuk', 'udaranya',
            'alam terbuka', 'dekat alam', 'natural', 'alami'
        ]
    },

    'pelayanan': {
        'display_name': '👥 Pelayanan',
        'description': 'Staff ramah, kebersihan, keamanan, dll',
        'keywords': [
            'ramah', 'baik', 'sopan', 'murah senyum',
            'kurang ramah', 'jutek', 'acuh', 'tidak ramah',
            'staff', 'penjaga', 'petugas', 'keamanan',
            'bersih', 'kotor', 'terjaga', 'terawat',
            'aman', 'nyaman', 'aman-aman'
        ]
    },

    'harga': {
        'display_name': '💰 Harga/Value',
        'description': 'Harga tiket, mahal/murah, worth it, dll',
        'keywords': [
            'mahal', 'murah', 'terjangkau', 'harga', 'tiket',
            'biaya', 'bayar', 'gratis', 'cuma-cuma',
            'worth', 'sayang', 'pas', 'sesuai', 'promo',
            'diskon', 'harga normal', 'harga tinggi'
        ]
    },

    'akses': {
        'display_name': '🚗 Aksesibilitas',
        'description': 'Jalan, kemudahan akses, jarak, dll',
        'keywords': [
            'jauh', 'dekat', 'jalan', 'aksesibilitas',
            'jalan rusak', 'jalan bagus', 'mudah',
            'sulit', 'licin', 'naik', 'pendakian',
            'tanjakan', 'transportasi', 'parkir luas',
            'lalu lintas', 'kemacetan', 'ramai'
        ]
    },

    'keamanan': {
        'display_name': '🔒 Keamanan',
        'description': 'Keamanan, ketenangan, bahaya, dll',
        'keywords': [
            'aman', 'tenang', 'sepi', 'ramai', 'bahaya',
            'licin', 'tanda bahaya', 'penjaga', 'keamanan',
            'terjaga', 'aman-aman', 'merasa aman'
        ]
    }
}

# Verify keyword count
for aspect, data in ASPECTS.items():
    print(f"{aspect}: {len(data['keywords'])} keywords")
