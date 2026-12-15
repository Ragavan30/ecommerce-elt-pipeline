-- Small static reference dimension, defined inline
select * from (values
    (1,  'Wireless Mouse',             'Electronics'),
    (2,  'Mechanical Keyboard',        'Electronics'),
    (3,  'USB-C Hub',                  'Electronics'),
    (4,  'Noise-Cancelling Headphones','Electronics'),
    (5,  'Running Shoes',              'Apparel'),
    (6,  'Denim Jacket',               'Apparel'),
    (7,  'Cotton T-Shirt',             'Apparel'),
    (8,  'Yoga Mat',                   'Sports'),
    (9,  'Water Bottle',               'Sports'),
    (10, 'Dumbbell Set',               'Sports'),
    (11, 'Desk Lamp',                  'Home'),
    (12, 'Coffee Maker',               'Home'),
    (13, 'Bedsheet Set',               'Home'),
    (14, 'Backpack',                   'Accessories'),
    (15, 'Sunglasses',                 'Accessories'),
    (16, 'Wrist Watch',                'Accessories'),
    (17, 'Novel Paperback',            'Books'),
    (18, 'Cookbook',                   'Books'),
    (19, 'Notebook Pack',              'Stationery'),
    (20, 'Gel Pen Set',                'Stationery')
) as t(product_id, product_name, category)
