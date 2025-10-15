import requests
import streamlit as st
###Showing 2500 records
API_KEY = "c9676663-51d9-49c5-8ab1-58a7df6f8121"
url = "https://api.harvardartmuseums.org/object"
st.set_page_config(layout="wide")
st.markdown("<h1 style='text-align: center; color: green;'>🏛️ Harvard Artifacts Collection 🏛️</h1>", unsafe_allow_html=True)
classification = st.text_input("Enter a classification")
button = st.button("Show")
def total_records(API_KEY, url, classification):
            all_inventory = []
            for pages in range(1, 26):
                params = {
                    "apikey": API_KEY,
                    "size": 100,
                    "page": pages,
                    "classification": classification
                        }
                response = requests.get(url, params)
                if response.status_code == 200:
                    data = response.json()
                    all_inventory.extend(data['records'])
            metadata = []
            media = []
            colors = []
    
            for x in all_inventory:
                metadata.append(dict(
                id = x.get('id'),
                title = x.get('title'),
                culture = x.get('culture'),
                period = x.get('period'),
                century = x.get('century'),
                medium = x.get('medium'),
                dimensions = x.get('dimensions'),
                description = x.get('description'),
                department = x.get('department'),
                classification = x.get('classification'),
                accessionyear = x.get('accessionyear'),
                accessionmethod = x.get('accessionmethod'),
                creditline = x.get('creditline')))
    
                media.append(dict(
                objectid = x['objectid'],
                imagecount = x['imagecount'],
                mediacount = x['mediacount'],
                colorcount = x['colorcount'], 
                ranknum = x['rank'],
                datebegin = x['datebegin'],
                dateend = x['dateend']))
    
                color_details = x.get('colors')
                if color_details:
                    for c in color_details:
                        colors.append(dict(
                            objectid = x['objectid'],
                            color = c['color'],
                            spectrum = c['spectrum'],
                            hue = c['hue'],
                            percent = c['percent'],
                            css3 = c['css3']))
            return metadata, media, colors
from streamlit_option_menu import option_menu
menu = option_menu(None,["Data as is","Insert into SQL Table","SQL Queries"], orientation="horizontal")
if button:
    if classification != '':
        
        metadata, media, colors = total_records(API_KEY, url, classification)
                
        c1,c2,c3 = st.columns(3)
        with c1:
              st.header("Artefact Metadata")
              st.json(metadata)
        with c2:
              st.header("Artefact Media")
              st.json(media)
        with c3:
              st.header("Artefact Colors")
              st.json(colors)
    else:
        st.write("Select a classification")

    
    
###Extracting data for each category metadata, media, colors


import pymysql
import pandas as pd


mydb = pymysql.connect (
    host='localhost',
    user='root',
    password='SriRenga2015',
    database='Harvard_Artefacts_Collections'
)
mycursor = mydb.cursor()

###Creating 3 SQL Tables

table1_harvard = """
CREATE TABLE IF NOT EXISTS Artefact_Metadata(
        id INT PRIMARY KEY,
        Title TEXT,
        Culture TEXT,
        Period TEXT,
        Century TEXT,
        Medium TEXT,
        Dimensions TEXT,
        Description TEXT,
        Department TEXT,
        Classification TEXT,
        Accessionyear INT,
        Accessionmethod TEXT
        )
        """
mycursor.execute(table1_harvard)
mydb.commit()


table2_harvard = """
CREATE TABLE IF NOT EXISTS Artefact_Media(
        objectid INT,
        imagecount INT,
        mediacount INTEGER,
        colorcount INTEGER,
        ranknum INT,
        datebegin INTEGER,
        dateend INTEGER,
        FOREIGN KEY(objectid)REFERENCES Artefact_Metadata(id)
        )
        """
mycursor.execute(table2_harvard)
mydb.commit()

table3_harvard = """
CREATE TABLE IF NOT EXISTS colors(
        objectid INT,
        color TEXT,
        spectrum TEXT,
        hue TEXT,
        percent REAL, 
        css3 TEXT,
        FOREIGN KEY(objectid)REFERENCES Artefact_Metadata(id)
        )
        """
mycursor.execute(table3_harvard)
mydb.commit()

if menu == "Insert into SQL Table":
    mycursor.execute("select distinct(classification) from Artefact_Metadata")
    result = mycursor.fetchall()
    classes_list = [x[0] for x in result]
    metadata, media, colors = total_records(API_KEY, url, classification)
    if classification not in classes_list:
        st.subheader("Insert the collected data")
        if st.button("Insert"):
        
                am_insertion = "insert into Artefact_Metadata (id, title, culture, period, century, medium, dimensions, description, department, classification, accessionyear, accessionmethod) values (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)"
                metadata_insert = []
                for x in metadata:
                    metadata_insert.append((
                        x.get('id'),
                        x.get('title'),
                        x.get('culture'),
                        x.get('period'),
                        x.get('century'),
                        x.get('medium'),
                        x.get('dimensions'),
                        x.get('description'),
                        x.get('department'),
                        x.get('classification'),
                        x.get('accessionyear'),
                        x.get('accessionmethod')
                    ))
                mycursor.executemany(am_insertion, metadata_insert)
                mydb.commit()

                ame_insertion = "insert into Artefact_Media (objectid, imagecount, mediacount, colorcount, ranknum, datebegin, dateend) values (%s, %s, %s, %s, %s, %s, %s)"
                media_insert = []
                for x in media:
                    media_insert.append((
                        x.get('objectid'),
                        x.get('imagecount'),
                        x.get('mediacount'),
                        x.get('colorcount'),
                        x.get('rank'),
                        x.get('datebegin'),
                        x.get('dateend')
                    ))
                mycursor.executemany(ame_insertion, media_insert)
                mydb.commit()

                c_insertion = "insert into colors (objectid, color, spectrum, hue, percent, css3) values (%s, %s, %s, %s, %s, %s)"
                colors_insert = []
                for x in colors:
                    colors_insert.append((
                        x.get('objectid'),
                        x.get('color'),
                        x.get('spectrum'),
                        x.get('hue'),
                        x.get('percent'),
                        x.get('css3')
                    ))
                mycursor.executemany(c_insertion, colors_insert)
                mydb.commit()
                st.success("Data has been inserted")
            
                st.header("Inserted Data:")
                st.divider()

                st.subheader("Artifacts Metadata")
                mycursor.execute("select * from Artefact_Metadata")
                result1 = mycursor.fetchall()
                columns = [i[0] for i in mycursor.description]
                df1 = pd.DataFrame(result1,columns=columns)
                st.dataframe(df1)

                st.subheader("Artifacts Media")
                mycursor.execute("select * from Artefact_Media")
                result2 = mycursor.fetchall()
                columns = [i[0] for i in mycursor.description]
                df2 = pd.DataFrame(result2,columns=columns)
                st.dataframe(df2)

                st.subheader("Artifacts Colors")
                mycursor.execute("select * from colors")
                result3 = mycursor.fetchall()
                columns = [i[0] for i in mycursor.description]
                df3 = pd.DataFrame(result3,columns=columns)
                st.dataframe(df3)
            
    else:
        st.write("Classification already exists")

        
###SQL QUERIES   
elif menu == "SQL Queries":
    dropdown = st.selectbox("Queries",
                             ("1.List all artifacts from the 19th-20th century century belonging to Japanese culture.",
                             "2.What are the unique cultures represented in the artifacts?",
                             "3.List all artifacts from the Modern period.",
                             "4.List artifact titles ordered by accession year in descending order.",
                             "5.How many artifacts are there per department?",
                             "6.Which artifacts have more than 1 image?",
                             "7.What is the average rank of all artifacts?",
                             "8.Which artifacts have a higher colorcount than mediacount?", 
                             "9.List all artifacts created between 1500 and 1600.",
                             "10.How many artifacts have no media files?", 
                             "11.What are all the distinct hues used in the dataset?",
                             "12.What are the top 5 most used colors by frequency?",
                             "13.What is the average coverage percentage for each hue?",
                             "14.List all colors used for a given artifact ID.",
                             "15.What is the total number of color entries in the dataset?",
                             "16.List artifact titles and hues for all artifacts belonging to the Byzantine culture.",
                             "17.List each artifact title with its associated hues.", 
                             "18.Get artifact titles, cultures, and media ranks where the period is not null.",
                             "19.Find artifact titles ranked in the top 10 that include the color hue 'Grey'.",
                             "20.How many artifacts exist per classification, and what is the average media count for each?", 
                             "21.What are the medium listed in Chinese Culture?",
                             "22.List the number of colors dated before 2005",
                             "23.What are list of spectrum which have the color Grey?",
                             "24.List all the artifacts title belonging to the Department of Modern & Contemporary Art.",
                             "25.List the dimensions where period is not null.",
                             "26.List the method of accession of all the artifacts mentioning the row number.",
                             "27.What is the total sum of rank?",
                             "28.What is the count of the objects whose media count is not zero?",
                             "29.What is the lowest rank mentioned in the data for an artifact?",
                             "30.List the artifacts that have percent greater or equal to 1 in terms of the color."))
                                                         


### Artefact_Metadata Queries
    if dropdown == "1.List all artifacts from the 19th-20th century century belonging to Japanese culture.": 
        query1 = """
            SELECT *
            FROM Artefact_Metadata
            WHERE Century = '19th-20th century' and Culture = 'Japanese'
        """
        mycursor.execute(query1)
        result = mycursor.fetchall()
        columns = [i[0] for i in mycursor.description]
        df = pd.DataFrame(result, columns = columns)
        st.dataframe(df)

    elif dropdown == "2.What are the unique cultures represented in the artifacts?":
        query2 = """
            SELECT DISTINCT Culture
            FROM Artefact_Metadata
        """
        mycursor.execute(query2)
        result = mycursor.fetchall()
        df = pd.DataFrame(result, columns = [['culture']])
        df
        st.dataframe(df)

    elif dropdown == "3.List all artifacts from the Modern period.": 
        query3 = """
            SELECT *
            FROM Artefact_Metadata
            WHERE Period = 'Modern'
        """
        mycursor.execute(query3)
        result = mycursor.fetchall()
        columns = [i[0] for i in mycursor.description]
        df = pd.DataFrame(result, columns = columns)
        df
        st.dataframe(df)

    elif dropdown == "4.List artifact titles ordered by accession year in descending order.":
        query4 = """
            SELECT Title, Accessionyear AS As_year
            FROM Artefact_Metadata
            Order by As_year, 'DESC'
        """
        mycursor.execute(query4)
        result = mycursor.fetchall()
        df = pd.DataFrame(result, columns = [['Title', 'AS_year']])
        st.dataframe(df)

    elif dropdown == "5.How many artifacts are there per department?":
        query5 = """
             SELECT department, COUNT(*) AS num_artifacts
            FROM Artefact_Metadata
            GROUP BY department
        """
        mycursor.execute(query5)
        result = mycursor.fetchall()
        df = pd.DataFrame(result, columns = [['department', 'num_artifacts']])
        df
        st.dataframe(df)

    elif dropdown == "6.Which artifacts have more than 1 image?":
        query6 = """
             SELECT objectid, imagecount
            FROM Artefact_Media
            WHERE imagecount > 1
        """
        mycursor.execute(query6)
        result = mycursor.fetchall()
        df = pd.DataFrame(result, columns = [['objectid', 'imagecount']])
        df
        st.dataframe(df)

    elif dropdown == "7.What is the average rank of all artifacts?":
        query7 = """
             SELECT AVG(ranknum)
            FROM Artefact_Media
        """
        mycursor.execute(query7)
        result = mycursor.fetchall()
        df = pd.DataFrame(result, columns = [['ranknum']])
        df
        st.dataframe(df)
        
    elif dropdown == "8.Which artifacts have a higher colorcount than mediacount?": 
        query8 = """
             SELECT colorcount
            FROM Artefact_Media
            GROUP BY colorcount, mediacount 
            WHERE colorcount > mediacount
        """
        mycursor.execute(query8)
        result = mycursor.fetchall()
        df = pd.DataFrame(result, columns = [['colorcount']])
        df
        st.bar_chart(df)
        st.dataframe(df)

    elif dropdown == "9.List all artifacts created between 1500 and 1600.": 
        query9 = """
             SELECT *
            FROM Artefact_Media
            WHERE datebegin >= 1500 and dateend <= 1600
        """
        mycursor.execute(query9)
        columns = [i[0] for i in mycursor.description]
        result = mycursor.fetchall()
        df = pd.DataFrame(result, columns = columns)
        df
        st.dataframe(df)
        
    elif dropdown == "10.How many artifacts have no media files?": 
        query10 = """
             SELECT *
            FROM Artefact_Media
            WHERE mediacount = 0
        """
        mycursor.execute(query10)
        result = mycursor.fetchall()
        columns = [i[0] for i in mycursor.description]
        df = pd.DataFrame(result, columns = columns)
        df
        st.dataframe(df)
        

    elif dropdown == "11.What are all the distinct hues used in the dataset?": 
        query11 = """
             SELECT DISTINCT (hue)
            FROM colors
            
        """
        mycursor.execute(query11)
        result = mycursor.fetchall()
        df = pd.DataFrame(result, columns = [['hue']])
        df
        st.dataframe(df)
        
    elif dropdown == "12.What are the top 5 most used colors by frequency?":
        query12 = """
            SELECT hue, COUNT(*) AS frequency
            FROM colors
            GROUP BY hue
            ORDER BY frequency DESC
            LIMIT 5
        """
        mycursor.execute(query12)
        result = mycursor.fetchall()
        df = pd.DataFrame(result, columns = [['hue', 'frequency']])
        df

    elif dropdown == "13.What is the average coverage percentage for each hue?":
        query13 = """
            SELECT hue, 
        	AVG(percent), COUNT(*) AS percentage,
            (COUNT(*) * 100.0) / (SELECT COUNT(*) FROM colors) AS average_coverage_percentage
            FROM colors
            GROUP BY hue
        """
        mycursor.execute(query13)
        result = mycursor.fetchall()
        df = pd.DataFrame(result, columns = [['hue', 'percent', 'percentage', 'average_coverage_percentage']])
        df

    elif dropdown == "14.List all colors used for a given artifact ID.":
        query14 = """ 
            SELECT DISTINCT hue, objectid
            FROM colors 
            WHERE objectid = '228017'
        """
        mycursor.execute(query14)
        result = mycursor.fetchall()
        df = pd.DataFrame(result, columns = [['hue', 'objectid']])
        df
            
    elif dropdown == "15.What is the total number of color entries in the dataset?":
        query15 = """
            SELECT color, COUNT(*) AS Total_count
            FROM colors
            GROUP BY color
        """
        mycursor.execute(query15)
        result = mycursor.fetchall()
        df = pd.DataFrame(result, columns = [['color', 'Total_count']])
        df

    elif dropdown == "16.List artifact titles and hues for all artifacts belonging to the Byzantine culture.":
        query16 = """
            SELECT title, hue
            FROM Artefact_Metadata 
            JOIN colors
            ON Artefact_Metadata.id = colors.objectid
            WHERE culture = 'Byzantine'
        """
        mycursor.execute(query16)
        result = mycursor.fetchall()
        df = pd.DataFrame(result, columns = [['title', 'hue']])
        df
    
    elif dropdown == "17.List each artifact title with its associated hues.":
        query17 = """
            SELECT title, hue
            FROM Artefact_Metadata 
            JOIN colors
            ON Artefact_Metadata.id = colors.objectid
            """
        mycursor.execute(query17)
        result = mycursor.fetchall()
        df = pd.DataFrame(result, columns = [['title', 'hue']])
        df    
    
    elif dropdown == "18.Get artifact titles, cultures, and media ranks where the period is not null.":
        query18 = """
            SELECT title, culture, ranknum, period
            FROM Artefact_Metadata 
            JOIN Artefact_Media
            ON Artefact_Metadata.id = Artefact_Media.objectid
            WHERE period is NOT NULL
            """
        mycursor.execute(query18)
        result = mycursor.fetchall()
        df = pd.DataFrame(result, columns = [['title', 'culture', 'ranknum', 'period']])
        df    

    elif dropdown == "19.Find artifact titles ranked in the top 10 that include the color hue 'Grey'.":
        query19 = """
            SELECT DISTINCT title
            FROM Artefact_Metadata 
			JOIN Artefact_Media
            ON Artefact_Metadata.id = Artefact_Media.objectid
            JOIN colors
            ON Artefact_Metadata.id = colors.objectid
            WHERE hue = 'Grey'
            """
        mycursor.execute(query19)
        result = mycursor.fetchall()
        df = pd.DataFrame(result, columns = [['title']])
        df 

    elif dropdown == "20.How many artifacts exist per classification, and what is the average media count for each?":
        query20 = """
            SELECT Classification,
            COUNT(*) AS total_artifacts,
            AVG(mediacount) AS average_mediacount
            FROM Artefact_Metadata 
			LEFT JOIN Artefact_Media
            ON Artefact_Metadata.id = Artefact_Media.objectid
            GROUP BY Classification
            Order by total_artifacts
            """
        mycursor.execute(query20)
        result = mycursor.fetchall()
        df = pd.DataFrame(result, columns = [['Classification', 'total_artifacts', 'average_mediacount']])
        df
        
    elif dropdown == "21.What are the medium listed in Chinese Culture?":
        query21 = """
             SELECT Medium
            FROM Artefact_Metadata 
            WHERE Culture = 'Chinese'
            """
        mycursor.execute(query21)
        result = mycursor.fetchall()
        df = pd.DataFrame(result, columns = [['Medium']])
        df

    elif dropdown == "22.List the number of colors dated before 2005":
        query22 = """
            SELECT colorcount, dateend AS DT_END
            FROM Artefact_Media
            Having DT_END <= 2005
            """
        mycursor.execute(query22)
        result = mycursor.fetchall()
        df = pd.DataFrame(result, columns = [['colorcount', 'DT_END']])
        df


    elif dropdown == "23.What are list of spectrum which have the color Grey?":
        query23 = """
            SELECT spectrum, hue
            FROM colors
            WHERE hue = 'Grey'
            """
        mycursor.execute(query23)
        result = mycursor.fetchall() 
        df = pd.DataFrame(result, columns = [['spectrum', 'hue']])
        df

    elif dropdown == "24.List all the artifacts title belonging to the Department of Modern & Contemporary Art.":
        query24 = """
            SELECT Title, Department
            From Artefact_Metadata 
            JOIN Artefact_Media
            on Artefact_Metadata.id = Artefact_Media.objectid
            WHERE Department = 'Department of Modern & Contemporary Art' 
            """
        mycursor.execute(query24)
        result = mycursor.fetchall()
        df = pd.DataFrame(result, columns = [['Title', 'Department']])
        df
        
    elif dropdown == "25.List the dimensions where period is not null.":
        query25 = """
            SELECT Dimensions, Period
            From Artefact_Metadata
            Where Period is not Null
            """
        mycursor.execute(query25)
        result = mycursor.fetchall()
        df = pd.DataFrame(result, columns = [['Dimensions', 'Period']])
        df

    elif dropdown == "26.List the method of accession of all the artifacts mentioning the row number.":
        query26 = """
            SELECT id, Department, Accessionmethod, ROW_NUMBER() OVER (PARTITION BY Department ORDER BY Classification) AS row_number_within_dept
            FROM Artefact_Metadata
            """
        mycursor.execute(query26)
        result = mycursor.fetchall()
        columns = [i[0] for i in mycursor.description]
        df = pd.DataFrame(result, columns = columns)
        df

    elif dropdown == "27.What is the total sum of rank?":
        query27 = """
            SELECT objectid, ranknum, mediacount, SUM(ranknum) 
            OVER (PARTITION BY mediacount) AS total_ranks
            From Artefact_Media;
            """
        mycursor.execute(query27)
        result = mycursor.fetchall()
        df = pd.DataFrame(result, columns = [['objectid', 'ranknum', 'mediacount', 'total_ranks']])
        df

    elif dropdown == "28.What is the count of the objects whose media count is not zero?":
        query28 = """
            SELECT COUNT(*) AS total_obj
            From Artefact_Media
            WHERE mediacount != 0
            """
        mycursor.execute(query28)
        result = mycursor.fetchall()
        df = pd.DataFrame(result, columns = [['total_obj']])
        df

    elif dropdown == "29.What is the lowest rank mentioned in the data for an artifact?":
        query29 = """
            SELECT ranknum, objectid
            FROM Artefact_Media
            ORDER BY ranknum ASC
            LIMIT 1
            """
        mycursor.execute(query29)
        result = mycursor.fetchall()
        df = pd.DataFrame(result, columns = [['objectid', 'ranknum']])
        df

    elif dropdown == "30.List the artifacts that have percent greater or equal to 1 in terms of the color.":
        query30 = """
            SELECT percent, hue
            From colors
            WHERE percent >= 1 
            """
        mycursor.execute(query30)
        result = mycursor.fetchall()
        df = pd.DataFrame(result, columns = [['percent', 'hue']])
        df