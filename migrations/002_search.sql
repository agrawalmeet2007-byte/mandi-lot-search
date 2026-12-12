CREATE VIRTUAL TABLE lot_words USING fts5(crop,variety,state,market,producer,content='lots',content_rowid='id');
INSERT INTO lot_words(lot_words) VALUES('rebuild');
CREATE TRIGGER lot_words_insert AFTER INSERT ON lots BEGIN
 INSERT INTO lot_words(rowid,crop,variety,state,market,producer)
 VALUES(new.id,new.crop,new.variety,new.state,new.market,new.producer);
END;
