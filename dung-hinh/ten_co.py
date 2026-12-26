"""Tên tiếng Việt và nhóm của từng cơ."""
from giai_phau import hop

# (mã, tên, các mẩu tên trong mô hình giải phẫu). Cơ thuộc nhóm đầu tiên khớp tên.
NHOM = [
    ('cang_chan', 'Cẳng chân', ['tibialis', 'extensor digitorum longus', 'extensor hallucis', 'fibularis', 'flexor digitorum longus', 'flexor hallucis']),
    ('nguc', 'Ngực', ['pectoralis', 'subclavius']), ('xo', 'Lưng xô', ['latissimus dorsi', 'teres major']), ('thang', 'Cơ thang', ['trapezius']),
    ('vai_sau', 'Vai sau', ['Spinal part of # deltoid', 'infraspinatus', 'supraspinatus', 'teres minor', 'subscapularis']), ('vai', 'Vai trước và giữa', ['deltoid']),
    ('tay_truoc', 'Tay trước', ['biceps brachii', 'brachialis', 'coracobrachialis']), ('tay_sau', 'Tay sau', ['triceps brachii', 'anconeus']),
    ('cang_tay', 'Cẳng tay', ['brachioradialis', 'carpi', 'palmaris', 'extensor digitorum', 'extensor digiti', 'digitorum superficialis', 'digitorum profundus', 'pronator', 'pollicis', 'supinator', 'extensor indicis']),
    ('bung', 'Bụng', ['rectus abdominis']), ('lien_suon', 'Liên sườn', ['oblique', 'serratus anterior', 'transversus abdominis']), ('lung_duoi', 'Lưng dưới', ['thoracolumbar', 'iliocostalis lumborum', 'iliocostalis thoracis', 'longissimus thoracis', 'spinalis thoracis', 'multifidus', 'quadratus lumborum', 'serratus posterior inferior']),
    ('mong', 'Mông', ['gluteus', 'tensor fasciae', 'piriformis', 'gemellus', 'obturator', 'quadratus femoris']), ('dui_truoc', 'Đùi trước', ['rectus femoris', 'vastus', 'sartorius']),
    ('dui_sau', 'Đùi sau', ['biceps femoris', 'semimembranosus', 'semitendinosus']), ('dui_trong', 'Đùi trong', ['adductor', 'pectineus', 'gracilis']),
    ('bap_chan', 'Bắp chân', ['gastrocnemius', 'soleus', 'calcaneal', 'popliteus', 'plantaris']), ('co', 'Cổ', ['sternocleidomastoid', 'splenius', 'levator scapulae', 'sternohyoid', 'omohyoid', 'scalenus', 'iliocostalis cervicis', 'longissimus', 'semispinalis']),
    # nhóm thêm sau để cuối, vì app dùng lại nhớ số thứ tự
    ('giua_vai', 'Giữa hai bả vai', ['rhomboid', 'serratus posterior superior']), ('gap_hong', 'Cơ gập háng sâu', ['psoas major', 'iliacus']),
]
VIET = {
    'flexor digitorum longus': 'Cơ gấp các ngón chân dài', 'flexor digitorum profundus': 'Cơ gấp các ngón tay sâu', 'flexor hallucis longus': 'Cơ gấp ngón chân cái dài',
    'flexor pollicis longus': 'Cơ gấp ngón cái dài', 'scalenus anterior': 'Cơ bậc thang trước', 'scalenus medius': 'Cơ bậc thang giữa', 'scalenus posterior': 'Cơ bậc thang sau',
    'supraspinatus': 'Cơ trên gai', 'tibialis posterior': 'Cơ chày sau', 'Short head of # biceps femoris': 'Cơ nhị đầu đùi, đầu ngắn', 'Long head of # biceps femoris': 'Cơ nhị đầu đùi, đầu dài',
    'Abdominal part of # pectoralis': 'Cơ ngực lớn, phần bụng', 'Clavicular part of # pectoralis': 'Cơ ngực lớn, phần đòn', 'Sternocostal part of # pectoralis': 'Cơ ngực lớn, phần ức sườn',
    'Acromial part of # deltoid': 'Cơ delta, phần giữa', 'Clavicular part of # deltoid': 'Cơ delta, phần trước', 'Spinal part of # deltoid': 'Cơ delta, phần sau',
    'Ascending part of # trapezius': 'Cơ thang, phần dưới', 'Transverse part of # trapezius': 'Cơ thang, phần giữa', 'Descending part of # trapezius': 'Cơ thang, phần trên',
    'Humeral head of # flexor carpi ulnaris': 'Cơ gấp cổ tay trụ, đầu cánh tay', 'Ulnar head of # flexor carpi ulnaris': 'Cơ gấp cổ tay trụ, đầu trụ',
    'Humeral head of # pronator': 'Cơ sấp tròn, đầu cánh tay', 'Ulnar head of # pronator': 'Cơ sấp tròn, đầu trụ',
    'Lateral head of # gastrocnemius': 'Cơ bụng chân, đầu ngoài', 'Medial head of # gastrocnemius': 'Cơ bụng chân, đầu trong',
    'Lateral head of # triceps': 'Cơ tam đầu cánh tay, đầu ngoài', 'Long head of # triceps': 'Cơ tam đầu cánh tay, đầu dài', 'Medial head of # triceps': 'Cơ tam đầu cánh tay, đầu trong',
    'Long head of # biceps brachii': 'Cơ nhị đầu cánh tay, đầu dài', 'Short head of # biceps brachii': 'Cơ nhị đầu cánh tay, đầu ngắn',
    'abductor pollicis longus': 'Cơ dạng ngón cái dài', 'adductor longus': 'Cơ khép dài', 'adductor magnus': 'Cơ khép lớn', 'anconeus': 'Cơ khuỷu', 'coracobrachialis': 'Cơ quạ cánh tay',
    'brachialis': 'Cơ cánh tay', 'brachioradialis': 'Cơ cánh tay quay', 'calcaneal tendon': 'Gân gót', 'extensor carpi radialis brevis': 'Cơ duỗi cổ tay quay ngắn',
    'extensor carpi radialis longus': 'Cơ duỗi cổ tay quay dài', 'extensor carpi ulnaris (2)': 'Cơ duỗi cổ tay trụ, đầu trụ', 'extensor carpi ulnaris': 'Cơ duỗi cổ tay trụ',
    'extensor digiti minimi': 'Cơ duỗi ngón út', 'extensor digitorum longus': 'Cơ duỗi các ngón chân dài', 'extensor digitorum': 'Cơ duỗi các ngón tay',
    'extensor hallucis longus': 'Cơ duỗi ngón chân cái dài', 'extensor pollicis brevis': 'Cơ duỗi ngón cái ngắn', 'extensor pollicis longus': 'Cơ duỗi ngón cái dài', 'external oblique': 'Cơ chéo bụng ngoài',
    'fibularis brevis': 'Cơ mác ngắn', 'fibularis longus': 'Cơ mác dài', 'fibularis tertius': 'Cơ mác ba', 'flexor carpi radialis': 'Cơ gấp cổ tay quay',
    'flexor digitorum superficialis (2)': 'Cơ gấp các ngón tay nông, đầu quay', 'flexor digitorum superficialis': 'Cơ gấp các ngón tay nông', 'gluteus maximus': 'Cơ mông lớn', 'gluteus medius': 'Cơ mông nhỡ',
    'gracilis': 'Cơ thon', 'iliotibial': 'Dải chậu chày', 'infraspinatus': 'Cơ dưới gai', 'latissimus dorsi': 'Cơ lưng rộng', 'levator scapulae': 'Cơ nâng vai', 'omohyoid': 'Cơ vai móng',
    'palmaris longus': 'Cơ gan tay dài', 'pectineus': 'Cơ lược', 'thoracolumbar': 'Mạc ngực thắt lưng', 'rectus abdominis': 'Cơ thẳng bụng', 'rectus femoris': 'Cơ thẳng đùi', 'sartorius': 'Cơ may',
    'semimembranosus': 'Cơ bán màng', 'semitendinosus': 'Cơ bán gân', 'serratus anterior': 'Cơ răng trước', 'soleus': 'Cơ dép', 'splenius capitis': 'Cơ gối đầu', 'sternocleidomastoid': 'Cơ ức đòn chũm',
    'sternohyoid': 'Cơ ức móng', 'tensor fasciae': 'Cơ căng mạc đùi', 'teres major': 'Cơ tròn lớn', 'teres minor': 'Cơ tròn bé', 'tibialis anterior': 'Cơ chày trước', 'vastus lateralis': 'Cơ rộng ngoài',
    'vastus medialis': 'Cơ rộng trong', 'Linea alba': 'Đường trắng',
    'rhomboid major': 'Cơ trám lớn', 'rhomboid minor': 'Cơ trám bé', 'subscapularis': 'Cơ dưới vai', 'pectoralis minor': 'Cơ ngực bé', 'subclavius': 'Cơ dưới đòn',
    'iliocostalis lumborum': 'Cơ chậu sườn thắt lưng', 'iliocostalis thoracis': 'Cơ chậu sườn ngực', 'iliocostalis cervicis': 'Cơ chậu sườn cổ',
    'longissimus thoracis': 'Cơ dài ngực', 'longissimus cervicis': 'Cơ dài cổ', 'longissimus capitis': 'Cơ dài đầu', 'semispinalis thoracis': 'Cơ bán gai ngực', 'semispinalis cervicis': 'Cơ bán gai cổ',
    'semispinalis capitis': 'Cơ bán gai đầu', 'spinalis thoracis': 'Cơ gai ngực', 'multifidus lumborum': 'Cơ nhiều chân thắt lưng', 'multifidus thoracis': 'Cơ nhiều chân ngực', 'quadratus lumborum': 'Cơ vuông thắt lưng',
    'splenius cervicis': 'Cơ gối cổ', 'serratus posterior superior': 'Cơ răng sau trên', 'serratus posterior inferior': 'Cơ răng sau dưới', 'internal oblique': 'Cơ chéo bụng trong', 'transversus abdominis': 'Cơ ngang bụng',
    'psoas major': 'Cơ thắt lưng lớn', 'iliacus': 'Cơ chậu', 'gluteus minimus': 'Cơ mông bé', 'piriformis': 'Cơ hình lê', 'gemellus superior': 'Cơ sinh đôi trên', 'gemellus inferior': 'Cơ sinh đôi dưới',
    'obturator internus': 'Cơ bịt trong', 'obturator externus': 'Cơ bịt ngoài', 'quadratus femoris': 'Cơ vuông đùi', 'adductor brevis': 'Cơ khép ngắn', 'adductor minimus': 'Cơ khép bé', 'vastus intermedius': 'Cơ rộng giữa',
    'popliteus': 'Cơ khoeo', 'plantaris': 'Cơ gan chân gầy', 'supinator': 'Cơ ngửa', 'pronator quadratus': 'Cơ sấp vuông', 'extensor indicis': 'Cơ duỗi ngón trỏ',
}


def nhom_cua(ten): return next((k for k, (_, _, ms) in enumerate(NHOM) if any(hop(ten, q) for q in ms)), -1)


def viet(ten):
    a = next(v for k, v in VIET.items() if hop(ten, k)); return a + (' (trái)' if 'left' in ten.lower() else ' (phải)' if 'right' in ten.lower() else '')
