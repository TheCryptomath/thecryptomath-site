-- Apply once to the D1 database bound as RESOURCE_CLICKS.
CREATE TABLE IF NOT EXISTS resource_clicks (
  date TEXT NOT NULL,
  tool TEXT NOT NULL,
  language TEXT NOT NULL CHECK(language IN ('fr','en')),
  affiliate INTEGER NOT NULL CHECK(affiliate IN (0,1)),
  action TEXT NOT NULL CHECK(action IN ('open','bitcoin','ethereum','unlocks','tutorial')),
  channel TEXT NOT NULL CHECK(channel IN ('telegram','x','newsletter','youtube','discord','autre')),
  clicks INTEGER NOT NULL DEFAULT 1 CHECK(clicks > 0),
  PRIMARY KEY (date, tool, language, affiliate, action, channel)
) WITHOUT ROWID;
