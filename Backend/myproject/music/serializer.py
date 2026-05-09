from rest_framework import serializers
from .models import *
class ArtistSerializer(serializers.ModelSerializer):
    total_song = serializers.SerializerMethodField()
    total_album = serializers.SerializerMethodField()
    class Meta:
        model = Artists
        fields = '__all__'
    def get_total_song(self, obj):
        return obj.track_set.count()

    def get_total_album(self, obj):
        return obj.album_set.count()
class TrackSerializer(serializers.ModelSerializer):
    image_url = serializers.SerializerMethodField()
    file = serializers.SerializerMethodField()
    artists = serializers.CharField(source='artists.name', allow_null=True, default=None)

    class Meta:
        model = Track
        fields = '__all__'  # Hoặc liệt kê cụ thể: ['id', 'title', 'artists', 'album', 'duration', ...]

    def get_image_url(self, obj):
        request = self.context.get('request')
        if obj.image_url and hasattr(obj.image_url, 'url'):
            return request.build_absolute_uri(obj.image_url.url)
        return None

    def get_file(self, obj):
        request = self.context.get('request')
        if obj.file and hasattr(obj.file, 'url'):
            return request.build_absolute_uri(obj.file.url)
        return None
class AlbumSerializer(serializers.ModelSerializer):
    # Trường nhận file upload từ client (không xuất hiện trong response)
    image_file = serializers.ImageField(write_only=True, required=False)

    # Trường trả về URL tuyệt đối khi đọc
    image_url = serializers.SerializerMethodField(read_only=True)

    track_count = serializers.SerializerMethodField(read_only=True)

    class Meta:
        model = Album
        fields = '__all__'
        # Đảm bảo trường image_url gốc của model không bị conflict
        extra_kwargs = {
            'image_url': {'read_only': True},
        }

    def get_image_url(self, obj):
        request = self.context.get('request')
        if obj.image_url and request:
            return request.build_absolute_uri(obj.image_url.url)
        return None

    def get_track_count(self, obj):
        return obj.track_set.count()

    def create(self, validated_data):
        # Tách file ảnh ra khỏi validated_data (nếu có)
        image_file = validated_data.pop('image_file', None)
        album = super().create(validated_data)
        if image_file:
            album.image_url = image_file
            album.save()
        return album

    def update(self, instance, validated_data):
        image_file = validated_data.pop('image_file', None)
        instance = super().update(instance, validated_data)
        if image_file:
            # Xóa ảnh cũ nếu cần
            if instance.image_url:
                instance.image_url.delete(save=False)
            instance.image_url = image_file
            instance.save()
        return instance
class ProfileSerializer(serializers.ModelSerializer):
    class Meta:
        model = CustomUser
        fields = '__all__'
class TrackASerializer(serializers.ModelSerializer):
    artists= serializers.CharField(source='artists.name')
    album= serializers.SerializerMethodField()
    image_url=serializers.SerializerMethodField()
    class Meta:
        model = Track
        fields = ['id','title','duration','release_date','is_Prenium','file','image_url','artists','album']
    def get_image_url(self, obj):
     request = self.context.get('request')
     return request.build_absolute_uri(obj.image_url.url)
    def get_album(self,obj):
     return obj.album.title if obj.album else None
class ListTrackFromAlbumSerializer(serializers.ModelSerializer):
    track_set = serializers.SerializerMethodField()
    artists= serializers.CharField(source='artists.name')
    image_url=serializers.SerializerMethodField()
    def get_image_url(self, obj):
     request = self.context.get('request')
     return request.build_absolute_uri(obj.image_url.url)
    def get_track_set(self,obj):
        tracks= obj.track_set.filter(category='audio')
        return TrackASerializer(tracks,many=True, context=self.context).data
    class Meta: 
        model = Album
        fields = ['title','artists','image_url','decription','release_date','track_set']
class PlaylistSerializer(serializers.ModelSerializer):
    image_url=serializers.SerializerMethodField()
    song = TrackASerializer(many=True)
    users = serializers.CharField(source='users.username')
    class Meta:
        model=Playlist
        fields='__all__'
    def get_image_url(self,obj):
        if obj.image_url:
           request=self.context.get('request')
           return request.build_absolute_uri(obj.image_url.url)
        else:
            return None