import fitz

def create_sample_pdf(path):
    doc = fitz.open()
    page = doc.new_page()
    page.insert_text((50, 50), "Hello CAPSULE PDF Test!", fontsize=20)
    doc.save(path)
    doc.close()

if __name__ == "__main__":
    create_sample_pdf("tests/fixtures/test_data/sample.pdf")
