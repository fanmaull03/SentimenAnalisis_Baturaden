WISATA_LIST = {
    'lokawisata_baturraden': {
        'name': 'Lokawisata Baturraden',
        'google_maps_url': 'https://maps.app.goo.gl/24uin2xATTTjS52t9',
        'estimated_reviews': 35000,  # Estimasi jumlah review bisa disesuaikan
        'location': 'Baturraden, Purwokerto'
    },
    'curug_ceheng': {
        'name': 'Curug Ceheng',
        'google_maps_url': 'https://maps.app.goo.gl/6Zaz3bE2T1zGv7eRA',
        'estimated_reviews': 1500,
        'location': 'Desa Ceheng, Baturraden'
    },
    'telaga_sunyi': {
        'name': 'Telaga Sunyi',
        'google_maps_url': 'https://maps.app.goo.gl/v9WJpg9nMivf8XYcA',
        'estimated_reviews': 4800,
        'location': 'Limpakuwus, Sumbang'
    },
    'hutan_pinus_limpakuwus': {
        'name': 'Hutan Pinus Limpakuwus',
        'google_maps_url': 'https://maps.app.goo.gl/1FiDmAprkgMJF3Ao6',
        'estimated_reviews': 12000,
        'location': 'Limpakuwus, Sumbang'
    },
    'baturraden_adventure_forest': {
        'name': 'Baturraden Adventure Forest',
        'google_maps_url': 'https://maps.app.goo.gl/QgAZb1QH9aG8tMvg7',
        'estimated_reviews': 1200,
        'location': 'Karangsalam, Baturraden'
    },
    'curug_telu': {
        'name': 'Curug Telu',
        'google_maps_url': 'https://maps.app.goo.gl/5jzraXt8MB9Wmg6z7',
        'estimated_reviews': 2800,
        'location': 'Karangsalam, Baturraden'
    },
    'curug_penganten': {
        'name': 'Curug Penganten',
        'google_maps_url': 'https://maps.app.goo.gl/d6Kd98mYMVy2SJj38',
        'estimated_reviews': 400,
        'location': 'Karangsalam, Baturraden'
    }
}

# Total estimated reviews
total = sum(w['estimated_reviews'] for w in WISATA_LIST.values())
print(f"Total estimated reviews: {total}")
