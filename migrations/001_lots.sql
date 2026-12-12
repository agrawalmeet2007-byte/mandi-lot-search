CREATE TABLE lots (
 id INTEGER PRIMARY KEY AUTOINCREMENT,
 crop TEXT NOT NULL, variety TEXT NOT NULL, state TEXT NOT NULL,
 market TEXT NOT NULL, producer TEXT NOT NULL,
 price_paise INTEGER NOT NULL CHECK(price_paise > 0),
 kg INTEGER NOT NULL CHECK(kg > 0), arrived INTEGER NOT NULL
);
CREATE INDEX price_order ON lots(price_paise,id);
CREATE INDEX arrival_order ON lots(arrived,id);
CREATE INDEX state_price ON lots(state,price_paise,id);
CREATE INDEX state_arrival ON lots(state,arrived,id);
CREATE INDEX crop_price ON lots(crop,price_paise,id);
CREATE INDEX crop_arrival ON lots(crop,arrived,id);
CREATE TRIGGER immutable_update BEFORE UPDATE ON lots BEGIN
 SELECT RAISE(ABORT,'lots are append-only');
END;
CREATE TRIGGER immutable_delete BEFORE DELETE ON lots BEGIN
 SELECT RAISE(ABORT,'lots are append-only');
END;
