CREATE TABLE IF NOT EXISTS review_comments (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    review_id UUID NOT NULL REFERENCES reviews(id) ON DELETE CASCADE,
    user_id UUID NOT NULL REFERENCES users(id),
    text TEXT NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS review_reactions (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    review_id UUID NOT NULL REFERENCES reviews(id) ON DELETE CASCADE,
    user_id UUID REFERENCES users(id),
    reaction_type VARCHAR(10) NOT NULL CHECK (reaction_type IN ('like', 'dislike')),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(review_id, user_id, reaction_type)
);

CREATE TABLE IF NOT EXISTS review_tags (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    review_id UUID NOT NULL REFERENCES reviews(id) ON DELETE CASCADE,
    tag VARCHAR(50) NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(review_id, tag)
);

CREATE TABLE IF NOT EXISTS comment_reactions (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    comment_id UUID NOT NULL REFERENCES review_comments(id) ON DELETE CASCADE,
    user_id UUID REFERENCES users(id),
    reaction_type VARCHAR(10) NOT NULL CHECK (reaction_type IN ('like', 'dislike')),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(comment_id, user_id, reaction_type)
);

CREATE INDEX IF NOT EXISTS idx_review_comments_review_id ON review_comments(review_id);
CREATE INDEX IF NOT EXISTS idx_review_comments_user_id ON review_comments(user_id);
CREATE INDEX IF NOT EXISTS idx_review_reactions_review_id ON review_reactions(review_id);
CREATE INDEX IF NOT EXISTS idx_review_reactions_type ON review_reactions(reaction_type);
CREATE INDEX IF NOT EXISTS idx_review_tags_review_id ON review_tags(review_id);
CREATE INDEX IF NOT EXISTS idx_review_tags_tag ON review_tags(tag);
CREATE INDEX IF NOT EXISTS idx_comment_reactions_comment_id ON comment_reactions(comment_id);

CREATE OR REPLACE VIEW v_review_summary AS
SELECT
    r.id,
    r.customer_id,
    r.order_id,
    r.rating,
    r.comment,
    r.created_at,
    r.updated_at,
    COUNT(DISTINCT rc.id) AS comments_count,
    COUNT(DISTINCT CASE WHEN rr.reaction_type = 'like' THEN rr.id END) AS likes_count,
    COUNT(DISTINCT CASE WHEN rr.reaction_type = 'dislike' THEN rr.id END) AS dislikes_count,
    ARRAY_AGG(DISTINCT rt.tag) FILTER (WHERE rt.tag IS NOT NULL) AS tags
FROM reviews r
LEFT JOIN review_comments rc ON r.id = rc.review_id
LEFT JOIN review_reactions rr ON r.id = rr.review_id
LEFT JOIN review_tags rt ON r.id = rt.review_id
WHERE r.deleted_at IS NULL
GROUP BY r.id, r.customer_id, r.order_id, r.rating, r.comment, r.created_at, r.updated_at;

CREATE OR REPLACE FUNCTION fn_get_review_full(p_review_id UUID)
RETURNS TABLE (
    review_id UUID,
    customer_id UUID,
    order_id UUID,
    rating INTEGER,
    comment TEXT,
    created_at TIMESTAMP,
    updated_at TIMESTAMP,
    likes_count BIGINT,
    dislikes_count BIGINT,
    tags TEXT[],
    comments JSONB
) AS $$
BEGIN
    RETURN QUERY
    SELECT
        r.id AS review_id,
        r.customer_id,
        r.order_id,
        r.rating,
        r.comment,
        r.created_at,
        r.updated_at,
        COUNT(DISTINCT CASE WHEN rr.reaction_type = 'like' THEN rr.id END) AS likes_count,
        COUNT(DISTINCT CASE WHEN rr.reaction_type = 'dislike' THEN rr.id END) AS dislikes_count,
        ARRAY_AGG(DISTINCT rt.tag) FILTER (WHERE rt.tag IS NOT NULL) AS tags,
        COALESCE(
            jsonb_agg(
                jsonb_build_object(
                    'id', rc.id,
                    'user_id', rc.user_id,
                    'text', rc.text,
                    'created_at', rc.created_at,
                    'likes', (SELECT COUNT(*) FROM comment_reactions cr WHERE cr.comment_id = rc.id AND cr.reaction_type = 'like'),
                    'dislikes', (SELECT COUNT(*) FROM comment_reactions cr WHERE cr.comment_id = rc.id AND cr.reaction_type = 'dislike')
                )
            ) FILTER (WHERE rc.id IS NOT NULL),
            '[]'::jsonb
        ) AS comments
    FROM reviews r
    LEFT JOIN review_reactions rr ON r.id = rr.review_id
    LEFT JOIN review_tags rt ON r.id = rt.review_id
    LEFT JOIN review_comments rc ON r.id = rc.review_id
    WHERE r.id = p_review_id AND r.deleted_at IS NULL
    GROUP BY r.id, r.customer_id, r.order_id, r.rating, r.comment, r.created_at, r.updated_at;
END;
$$ LANGUAGE plpgsql;

CREATE OR REPLACE FUNCTION sp_add_review_comment(
    p_review_id UUID,
    p_user_id UUID,
    p_text TEXT
)
RETURNS UUID AS $$
DECLARE
    v_comment_id UUID;
BEGIN
    INSERT INTO review_comments (review_id, user_id, text)
    VALUES (p_review_id, p_user_id, p_text)
    RETURNING id INTO v_comment_id;

    UPDATE reviews
    SET updated_at = CURRENT_TIMESTAMP
    WHERE id = p_review_id;

    RETURN v_comment_id;
END;
$$ LANGUAGE plpgsql;

CREATE OR REPLACE FUNCTION sp_add_review_reaction(
    p_review_id UUID,
    p_user_id UUID,
    p_reaction_type VARCHAR
)
RETURNS UUID AS $$
DECLARE
    v_reaction_id UUID;
BEGIN
    INSERT INTO review_reactions (review_id, user_id, reaction_type)
    VALUES (p_review_id, p_user_id, p_reaction_type)
    ON CONFLICT (review_id, user_id, reaction_type) DO NOTHING
    RETURNING id INTO v_reaction_id;

    IF v_reaction_id IS NULL THEN
        SELECT id INTO v_reaction_id
        FROM review_reactions
        WHERE review_id = p_review_id AND user_id = p_user_id AND reaction_type = p_reaction_type;
    END IF;

    UPDATE reviews
    SET updated_at = CURRENT_TIMESTAMP
    WHERE id = p_review_id;

    RETURN v_reaction_id;
END;
$$ LANGUAGE plpgsql;

CREATE OR REPLACE FUNCTION sp_add_review_tag(
    p_review_id UUID,
    p_tag VARCHAR
)
RETURNS UUID AS $$
DECLARE
    v_tag_id UUID;
BEGIN
    INSERT INTO review_tags (review_id, tag)
    VALUES (p_review_id, p_tag)
    ON CONFLICT (review_id, tag) DO NOTHING
    RETURNING id INTO v_tag_id;

    IF v_tag_id IS NULL THEN
        SELECT id INTO v_tag_id
        FROM review_tags
        WHERE review_id = p_review_id AND tag = p_tag;
    END IF;

    UPDATE reviews
    SET updated_at = CURRENT_TIMESTAMP
    WHERE id = p_review_id;

    RETURN v_tag_id;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER trg_review_comments_update_timestamp
    BEFORE UPDATE ON review_comments
    FOR EACH ROW
    EXECUTE FUNCTION trg_update_timestamp();

