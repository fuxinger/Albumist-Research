# A140-YFCC-SCHEMA/r1 – Metadaten ohne Vollkopie

15.12.2026 · Reine Schema- und Quellenprüfung. Es wurden keine Foto-, Personen- oder Zeitreihenzeilen ausgelesen, gespeichert oder veröffentlicht.

## Gemessener Aufbau

Der [Original-S3-Gegenstand](https://multimedia-commons.s3.amazonaws.com/tools/etc/yfcc100m_dataset.sql) lieferte HTTP 206 und `Content-Range: bytes 0-8388607/65644027904`. Die gelesenen 8 MiB enthielten den SQLite-Header und das vollständige Schema-Verzeichnis. Die Datei hat 1.024-Byte-Seiten, eine Tabelle `yfcc100m_dataset` mit Wurzelseite 2 und **keinen separaten Index** im Schema-Verzeichnis. `photoid INTEGER PRIMARY KEY` ist der Zeilenschlüssel, nicht der Nutzer- oder Zeitindex. Geprüft wurde nur `SELECT type,name,tbl_name,rootpage,sql FROM sqlite_master` per schreibgeschütztem SQLite auf einer temporären, anschließend gelöschten Sparse-Kopie.

| Felder | Typ |
|---|---|
| `photoid` | INTEGER PRIMARY KEY |
| `uid`, `unickname`, `datetaken`, `dateuploaded`, `capturedevice`, `title`, `description`, `usertags`, `machinetags`, `longitude`, `latitude` | TEXT |
| `accuracy` | INTEGER |
| `pageurl`, `downloadurl`, `licensename`, `licenseurl` | TEXT |
| `serverid`, `farmid` | INTEGER |
| `secret`, `secretoriginal`, `ext` | TEXT |
| `marker` | INTEGER |

Das öffentliche S3-Listing unter [tools/etc](https://multimedia-commons.s3.amazonaws.com/?list-type=2&prefix=tools%2Fetc%2F&delimiter=%2F) zeigt nur diese SQLite-Datei für den vollständigen Metadatenbestand, eine Vorlage und eine Video-Typenliste. Unter [data/](https://multimedia-commons.s3.amazonaws.com/?list-type=2&prefix=data%2F&delimiter=%2F) liegen die Medienpräfixe `data/images/` und `data/videos/`, keine gleichwertigen Metadaten-Shards.

## Wege für etwa 2.000 geeignete Gruppen

| Weg | Umfang und Dauer | Entscheidung |
|---|---|---|
| SQLite per HTTP Range | Einzelfoto-Suche über den Rowid-Baum ist prinzipiell möglich. Auswahl nach `uid`/Aufnahmezeit benötigt ohne passenden Index einen Scan. 65,64 GB entsprechen bei netto 25–100 MiB/s rund 42–10 min Transfer, ohne Parsing. Einzelne B-Tree-Page-Requests sind bei 1 KiB Seiten deutlich ungünstiger. | Nur für Schema und gezielte Foto-ID, kein effizienter Nutzerfilter. |
| [HF YFCC100M-Albums](https://huggingface.co/datasets/thaoshibe/YFCC100M-Albums/blob/2fe8a72bbc55c144e6c2edd78fce3db3d84a6f85/README.md) | Gepinnte, nutzerweise gruppierte Metadaten-Teilmenge: laut Karte 35.211 Gruppen und 47,22 Mio. Zeilen vor Deduplikation. Alle fünf benötigten Eingabefelder vorhanden. Listing zweier Shards, ohne deren CSVs zu lesen: mediane Dateigrößen 300.883 bzw. 678.719 Byte. 2.000 Dateien entsprechend grob 0,60–1,36 GB, sofern die Gruppen qualifizieren. Bei z. B. 2–10 Dateien/s rund 17–3 min reine Request-Zeit; zusätzliche Kandidaten, Download und Prüfung kommen dazu. Stromeinlesung pro Gruppe braucht nur begrenzten Arbeitsspeicher. | **Kürzester Weg nach Rechte- und Datenschutzprüfung**. Die Nutzer-, Inhalts- und Provenienzbedingungen der Teilmenge prüfen; weder 2.000 geeignete Gruppen noch repräsentative Abdeckung sind belegt. |
| Weitere HF-Funde | [34data/yfcc100m](https://huggingface.co/datasets/34data/yfcc100m): drei Parquet-Objekte, Hub-Speicherhinweis 6,31 GB, kein publizierter Lizenzwert in der API, Zielspalten ungeprüft. [CLIP-Teilmenge](https://huggingface.co/datasets/dalle-mini/YFCC100M_OpenAI_subset): ZIP-Medien, Hub-Speicherhinweis rund 1,96 TB und keine belegte passende Spaltenprojektion. | Kein Ersatz mit nachgewiesenen gleichwertigen Rechten und Feldern. |
| Kaggle-Mirrors | [forcewithme/yfcc100m-dataset](https://www.kaggle.com/datasets/forcewithme/yfcc100m-dataset) rund 4,33 GB, `Unknown`, OANet-Dateien statt belegter Nutzerzeitreihen; [YFCC100M SfM](https://www.kaggle.com/datasets/javidtheimmortal/yfcc100msfmdataset) rund 4,32 GB, Katalog `CC0`, Landmarken-/Kalibrierobjekte ohne belegtes passendes Nutzerschema. [Geotagged-Images](https://www.kaggle.com/datasets/habedi/large-dataset-of-geotagged-images) rund 99,63 GB, Katalog `CC BY-SA 4.0`, Zielspalten nicht verifiziert. Laufzeit nicht gemessen. | Kein Kaggle-Start. Mirror-Labels ersetzen die Originalbedingungen nicht. |
| GitHub-Läufer / bestehendes Oracle | Vollkopie plus Arbeitsdateien überschreitet die in der Anfrage genannten rund 14 GB auf GitHub. Kein Disk-Ausbau oder Oracle-Auftrag aus dieser Prüfung. Bei freigegebenem privaten Speicher und Geldrahmen wäre ein einmaliger Vollscan als Rückfallweg möglich, Dauer wie oben plus Gruppenbildung. | Vorab Platz, Datenweg, Limits und Freigabe prüfen. Keine Kopie in öffentliche CI-Artefakte. |

## Rechts- und Datenschutzgrenzen

[Offizielle YFCC-Kernseite](https://multimediacommons.wordpress.com/yfcc100m-core-dataset/): „subject to the relevant Webscope License Agreement“ für die Metadaten und „Creative Commons licenses chosen by their creators/uploaders“ für die Originalmedien. Der Volltext des Webscope-Vertrags lag beim Abruf nicht vor. [AWS-Registry](https://registry.opendata.aws/multimedia-commons/) weist CC0 den abgeleiteten Feature-Sätzen und Annotationen zu, nicht pauschal der SQLite-Metadatendatei oder den Flickr-Bildern. Die HF-Karte beansprucht keine neue Sammellizenz; bildbezogene Bedingungen bleiben je `licensename` und `licenseurl` relevant. Vor Verarbeitung die für den Metadatenbezug geltenden Bedingungen prüfen und nicht aus öffentlichem Zugriff auf Nutzungserlaubnis schließen.

Eine gehashte Nutzerkennung zusammen mit genauen Aufenthaltszeiten und Koordinaten bleibt potenziell zuordenbar. Falls der private Datenweg freigegeben ist, die Rohfelder nur für die begrenzte Qualifikationsprüfung verarbeiten, `uid` durch einen geheimen kontextgebundenen Schlüssel pseudonymisieren, je Person zusammenhalten und nur das erforderliche Zeit-/Ortsraster oder abgeleitete synthetische Fixtures freigeben. Kein Profilbezug, kein Bildabruf, keine öffentlichen Rohzeilen, keine externen Jobs aus diesem Bericht.
