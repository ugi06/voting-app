import random

def get_smart_pair(all_imgs, db_manager):
    """
    Az gösterilen resimleri önceliklendirerek bir çift seçer.
    """
    choices = db_manager.get_choices()
    view_counts = {img: 0 for img in all_imgs}
    
    for c in choices:
        a = c.get('img_a') or c.get('1')
        b = c.get('img_b') or c.get('2')
        if a in view_counts: view_counts[a] += 1
        if b in view_counts: view_counts[b] += 1
    
    if not view_counts: return random.sample(all_imgs, 2)
    
    min_val = min(view_counts.values())
    pool = [img for img, cnt in view_counts.items() if cnt <= min_val + 1]
    
    # Havuzda yeterli eleman yoksa tüm listeden seç
    if len(pool) < 2: pool = all_imgs
    
    return random.sample(pool, 2)