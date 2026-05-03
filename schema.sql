-- ============================================
-- About Page CMS - Database Schema
-- PostgreSQL
-- ============================================

-- Create the about table
CREATE TABLE IF NOT EXISTS about (
    id SERIAL PRIMARY KEY,
    company_name VARCHAR(255) NOT NULL,
    headline VARCHAR(500) NOT NULL,
    description TEXT NOT NULL,
    mission TEXT NOT NULL,
    vision TEXT NOT NULL,
    image_url TEXT,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Trigger to auto-update updated_at on every UPDATE
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = CURRENT_TIMESTAMP;
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER set_updated_at
BEFORE UPDATE ON about
FOR EACH ROW
EXECUTE FUNCTION update_updated_at_column();

-- Seed initial data (only one record is used)
INSERT INTO about (company_name, headline, description, mission, vision, image_url)
VALUES (
    'TechVision Inc.',
    'Building Tomorrow''s Solutions Today',
    'TechVision Inc. is a leading technology company founded in 2015, dedicated to crafting innovative digital solutions. With a team of over 200 passionate professionals, we have served more than 500 clients globally, helping them transform their ideas into powerful digital products.',
    'To empower businesses of all sizes with cutting-edge technology solutions that drive growth, efficiency, and lasting impact in the digital age.',
    'To be the most trusted technology partner globally — where innovation meets integrity, and every solution we build creates meaningful change in the world.',
    'https://images.unsplash.com/photo-1497366216548-37526070297c?w=800&q=80'
);